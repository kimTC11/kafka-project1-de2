from src.code_base import Loader, Cooker, Saver
from src.code_base.connectors import read_kafka_stream
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, LongType

class KafkaLoader(Loader):
    def __init__(self):
        super().__init__()
        self.df = None

    def run(self, spark: SparkSession, *arg, **kwargs):
        config = kwargs.get('config')
        self.df = read_kafka_stream(spark, config)
        return self.df

class RawEventCooker(Cooker):
    def __init__(self):
        super().__init__()
        self.raw_df = None

    def run(self, spark: SparkSession, loader: Loader, *args, **kwargs):
        schema = StructType([
            StructField("id", StringType(), True),
            StructField("collection", StringType(), True),
            StructField("current_url", StringType(), True),
            StructField("product_id", StringType(), True),
            StructField("referrer_url", StringType(), True),
            StructField("store_id", StringType(), True),
            StructField("user_agent", StringType(), True),
            StructField("api_version", StringType(), True),
            StructField("ip", StringType(), True),
            StructField("local_time", StringType(), True),
            StructField("time_stamp", LongType(), True)
        ])

        parsed_df = loader.df.select(
            F.from_json(F.col("value").cast("string"), schema).alias("data")
        ).select("data.*")

        filtered_df = parsed_df.filter(F.col("collection") == "view_product_detail")

        self.raw_df = filtered_df.select(
            F.col("id").alias("event_id"),
            F.col("product_id"),
            F.col("store_id"),
            F.col("current_url"),
            F.col("referrer_url"),
            F.col("user_agent"),
            F.col("collection"),
            F.col("api_version"),
            
            F.regexp_extract(F.col("user_agent"), "(?i)(firefox|msie|chrome|safari|trident|opera|edge|edg)", 1).alias("browser"),
            F.regexp_extract(F.col("user_agent"), "(?i)(windows|mac os|linux|iphone|ipad|android)", 1).alias("os"),
            
            F.col("ip").alias("ip_address"),
            F.to_timestamp(F.col("local_time"), "yyyy-MM-dd HH:mm:ss").alias("local_time"),
            
            F.date_format(F.from_unixtime(F.col("time_stamp")).cast("timestamp"), "yyyyMMdd").cast("int").alias("date_id"),
            F.to_date(F.from_unixtime(F.col("time_stamp")).cast("timestamp")).alias("full_date"),
            F.year(F.from_unixtime(F.col("time_stamp")).cast("timestamp")).alias("year"),
            F.month(F.from_unixtime(F.col("time_stamp")).cast("timestamp")).alias("month"),
            F.dayofmonth(F.from_unixtime(F.col("time_stamp")).cast("timestamp")).alias("day"),
            F.hour(F.from_unixtime(F.col("time_stamp")).cast("timestamp")).alias("hour_of_day"),
            
            F.regexp_extract(F.col("current_url"), r"\.([a-z]+)(?:/|$)", 1).alias("domain_name")
        ).withColumn(
            "device_id", F.md5(F.concat_ws("_", F.col("browser"), F.col("os")))
        ).withColumn(
            "referrer_id", F.md5(F.col("referrer_url"))
        ).withColumn(
            "country_code", F.col("domain_name")
        )
        
        return self.raw_df

class PostgresSaver(Saver):
    def __init__(self):
        super().__init__()

    def run(self, spark: SparkSession, cooker: Cooker, *args, **kwargs):
        config = kwargs.get('config')
        checkpoint_dir = config.get('kafka', {}).get('checkpoint_dir', "file:///tmp/checkpoint_star_schema_v2")
        
        db_host = config['bronze_db']['host']
        db_port = config['bronze_db']['port']
        db_name = config['bronze_db']['database']
        db_user = config['bronze_db']['username']
        db_pass = config['bronze_db']['password']

        def foreach_batch_func(df_batch, batch_id):
            def process_partition(partition):
                import psycopg2
                from psycopg2.extras import execute_values
                
                conn = psycopg2.connect(host=db_host, port=db_port, dbname=db_name, user=db_user, password=db_pass)
                conn.autocommit = True
                cursor = conn.cursor()
                
                rows = list(partition)
                if not rows:
                    conn.close()
                    return
                
                dates = { (r.date_id, r.full_date, r.year, r.month, r.day) for r in rows if r.date_id }
                devices = { (r.device_id, r.browser, r.os, r.user_agent) for r in rows if r.device_id }
                products = { (r.product_id,) for r in rows if r.product_id }
                stores = { (r.store_id,) for r in rows if r.store_id }
                domains = { (r.domain_name, r.country_code) for r in rows if r.domain_name }
                referrers = { (r.referrer_id, r.referrer_url) for r in rows if r.referrer_id }
                
                if dates:
                    execute_values(cursor, "INSERT INTO dim_date (date_id, full_date, year, month, day) VALUES %s ON CONFLICT (date_id) DO NOTHING", list(dates))
                if devices:
                    execute_values(cursor, "INSERT INTO dim_device (device_id, browser, os, user_agent) VALUES %s ON CONFLICT (device_id) DO NOTHING", list(devices))
                if products:
                    execute_values(cursor, "INSERT INTO dim_product (product_id) VALUES %s ON CONFLICT (product_id) DO NOTHING", list(products))
                if stores:
                    execute_values(cursor, "INSERT INTO dim_store (store_id) VALUES %s ON CONFLICT (store_id) DO NOTHING", list(stores))
                if domains:
                    execute_values(cursor, "INSERT INTO dim_domain (domain_name, country_code) VALUES %s ON CONFLICT (domain_name) DO NOTHING", list(domains))
                if referrers:
                    execute_values(cursor, "INSERT INTO dim_referrer (referrer_id, referrer_url) VALUES %s ON CONFLICT (referrer_id) DO NOTHING", list(referrers))
                
                domain_names = tuple({r.domain_name for r in rows if r.domain_name})
                domain_dict = {}
                if domain_names:
                    cursor.execute("SELECT domain_id, domain_name FROM dim_domain WHERE domain_name IN %s", (domain_names,))
                    domain_dict = {row[1]: row[0] for row in cursor.fetchall()}
                
                fact_rows = []
                for r in rows:
                    if not r.event_id: continue
                    d_id = domain_dict.get(r.domain_name)
                    fact_rows.append((
                        r.event_id, r.date_id, r.device_id, r.product_id, r.store_id, 
                        d_id, r.referrer_id, r.collection, r.api_version, r.ip_address, r.hour_of_day, r.local_time
                    ))
                
                if fact_rows:
                    execute_values(cursor, """
                        INSERT INTO fact_events (
                            event_id, date_id, device_id, product_id, store_id, domain_id, referrer_id, 
                            collection, api_version, ip_address, hour_of_day, local_time
                        ) VALUES %s ON CONFLICT (event_id) DO NOTHING
                    """, fact_rows)
                
                cursor.close()
                conn.close()

            df_batch.foreachPartition(process_partition)
            
        print("Starting PySpark Streaming to Postgres Star Schema with foreachPartition...")
        query = cooker.raw_df.writeStream \
            .foreachBatch(foreach_batch_func) \
            .option("checkpointLocation", checkpoint_dir) \
            .start()
            
        query.awaitTermination()
        query.stop()
        print("Streaming process finished.")
