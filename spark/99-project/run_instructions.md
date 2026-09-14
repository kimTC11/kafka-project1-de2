# Instructions to run the Streaming ETL and Dashboard system

This document provides detailed instructions on how to start the system, run the ETL process (Spark Streaming), and open the analytics Dashboard.

## 1. System Requirements
- Docker and Docker Compose are running (kafka, postgres, and spark-jupyter containers must be Up).
- Python Virtual Environment (.venv) has necessary libraries installed (streamlit, pandas, plotly, psycopg2-binary).

## 2. Start the ETL process (Spark Streaming)

The ETL process is responsible for listening to data from Kafka (topic: product_view_local_v4), processing it, and saving it to the Star Schema model on PostgreSQL.

To run this process, execute the following command in the Terminal (host machine):

```bash
docker exec spark-jupyter bash -c "cd /spark/99-project && spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1,org.postgresql:postgresql:42.7.3 \
  --master 'local[*]' \
  /spark/99-project/src/load/realtime/etl_streaming.py"
```

Note:
- This command will run continuously to listen for real-time data.
- Data will be automatically distributed into Dimension and Fact tables (fact_events).
- If you want to delete the checkpoint so Spark reads again from the beginning, go into the container and delete the directory configured in `config_prod.yaml` (example: `rm -rf /tmp/checkpoint_raw_events_realtime_v6`).

## 3. Run mock data (Optional)

If Kafka currently has no data, you can run the script to push data from MongoDB to Kafka:

```bash
../.venv/bin/python src/mongo_to_kafka.py
```

## 4. Start the Dashboard (Streamlit)

The Dashboard is built with Streamlit, querying directly into the PostgreSQL Star Schema to display reports.

To run the Dashboard, open a new Terminal tab and execute:

```bash
cd /Users/kimcuong/source/DEC/de-coaching-lab/spark/99-project
../.venv/bin/streamlit run dashboard.py
```

After running the above command, Streamlit will automatically open the browser to display the Dashboard (usually at http://localhost:8501).

## 5. List of available reports on the Dashboard
1. Top 10 most viewed products of the day.
2. Top 10 most viewed countries of the day (based on IP).
3. Top 5 sources (Referrer URL) of the day.
4. Views by Store ID of a country (from IP).
5. Hourly view distribution of a product.
6. Hourly view data by Browser and Operating System (OS).

You can use the Sidebar to switch between different analysis dates.
