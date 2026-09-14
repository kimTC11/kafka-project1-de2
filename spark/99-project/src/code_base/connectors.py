from pyspark.sql.session import SparkSession
from pyspark.sql import DataFrame


# file này dùng để chứa các hàm kết nối đến các nguồn dữ liệu khác nhau.


def dwh_table(spark: SparkSession, config: dict, table_name: str, schema: str):
    return spark.read.format("jdbc") \
        .option("url",
                f"jdbc:postgresql://{config['dwh']['host']}:{config['dwh']['port']}/{config['dwh']['datawarehouse']}") \
        .option("driver", "org.postgresql.Driver") \
        .option("dbtable", f"{schema}.{table_name}") \
        .option("user", config['dwh']['username']) \
        .option("password", config['dwh']['password']).load()


def dwh_query(spark: SparkSession, config: dict, query: str):
    return spark.read.format("jdbc") \
        .option("url",
                f"jdbc:postgresql://{config['dwh']['host']}:{config['dwh']['port']}/{config['dwh']['datawarehouse']}") \
        .option("driver", "org.postgresql.Driver") \
        .option("query", query) \
        .option("user", config['dwh']['username']) \
        .option("password", config['dwh']['password']).load()


def any_query(spark: SparkSession, config: dict, key: str, query: str) -> DataFrame:
    '''
    Function help you run any query in system with file yaml config and any \n
        :param spark: Spark Session, this is there you run job \n
        :param config: Config have type dictionary, it from folder config. There have all file yaml that is there infor system, conector, drive, env,..  \n
        :param key: Key is keyword you want to use key config \n
        :param query: SQL you want to run \n
    Output: \n
        spark.DataFrame
    '''

    def replace_url(txt, dict_):
        for key, value in dict_.items():
            txt = txt.replace(key.upper(), str(value))
        return txt

    engin = config[key]['engin_db']
    base_engin = config['config_base_template'][engin]
    url_ = replace_url(base_engin['url_template'], config[key])

    return spark.read.format(base_engin['type_driver']) \
        .option("url", url_) \
        .option("driver", base_engin['driver']) \
        .option("query", query) \
        .option("user", config[key]['username']) \
        .option("password", config[key]['password']) \
        .load()

def read_kafka_stream(spark: SparkSession, config: dict) -> DataFrame:
    """Reads a streaming DataFrame from Kafka using configurations in yaml."""
    kafka_brokers = config.get('kafka', {}).get('brokers')
    kafka_topic = config.get('kafka', {}).get('topic')
    kafka_user = config.get('kafka', {}).get('username')
    kafka_pass = config.get('kafka', {}).get('password')
    
    jaas_config = f'org.apache.kafka.common.security.plain.PlainLoginModule required username="{kafka_user}" password="{kafka_pass}";'
    
    return spark.readStream \
        .format("kafka") \
        .option("kafka.bootstrap.servers", kafka_brokers) \
        .option("subscribe", kafka_topic) \
        .option("startingOffsets", "earliest") \
        .option("kafka.security.protocol", "SASL_PLAINTEXT") \
        .option("kafka.sasl.mechanism", "PLAIN") \
        .option("kafka.sasl.jaas.config", jaas_config) \
        .option("maxOffsetsPerTrigger", 1000) \
        .load()

def any_write(df: DataFrame, config: dict, key: str, table_name: str, mode: str = "append"):
    """Writes a DataFrame to a JDBC source dynamically based on yaml config."""
    def replace_url(txt, dict_):
        for k, v in dict_.items():
            txt = txt.replace(k.upper(), str(v))
        return txt

    engin = config[key]['engin_db']
    base_engin = config['config_base_template'][engin]
    url_ = replace_url(base_engin['url_template'], config[key])

    df.write.format(base_engin['type_driver']) \
        .option("url", url_) \
        .option("driver", base_engin['driver']) \
        .option("dbtable", table_name) \
        .option("user", config[key]['username']) \
        .option("password", config[key]['password']) \
        .option("stringtype", "unspecified") \
        .mode(mode) \
        .save()
