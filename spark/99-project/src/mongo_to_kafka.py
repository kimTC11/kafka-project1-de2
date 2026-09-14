import time
import json
from pymongo import MongoClient
from confluent_kafka import Producer
from datetime import datetime
import uuid

# Configuration
MONGO_URI = "mongodb://host.docker.internal:27017"
DB_NAME = "kafka_db"
COLLECTION_NAME = "product_view"
KAFKA_BROKERS = "kafka-0:9092,kafka-1:9092,kafka-2:9092"
KAFKA_TOPIC = "product_view_local_v4"


def delivery_report(err, msg):
    if err is not None:
        print(f"Message delivery failed: {err}")
    else:
        print(f"Message delivered to {msg.topic()} [{msg.partition()}] at offset {msg.offset()}")

def main():
    print("Connecting to MongoDB...")
    mongo_client = MongoClient(MONGO_URI)
    db = mongo_client[DB_NAME]
    collection = db[COLLECTION_NAME]
    
    # Query all records
    print("Querying MongoDB...")
    records = collection.find({"collection": "view_product_detail"})
    
    # Push to Kafka
    print("Connecting to Kafka...")
    producer_conf = {
        'bootstrap.servers': KAFKA_BROKERS,
        'security.protocol': 'SASL_PLAINTEXT',
        'sasl.mechanism': 'PLAIN',
        'sasl.username': 'kafka',
        'sasl.password': 'UnigapKafka@2024'
    }
    producer = Producer(producer_conf)
    
    print("Starting to push real data...")
    count = 0
    for record in records:
        payload = json.dumps(record, default=str)
        while True:
            try:
                producer.produce(KAFKA_TOPIC, key=str(record["_id"]), value=payload, callback=delivery_report)
                break
            except BufferError:
                producer.poll(1)
        
        count += 1
        if count % 10000 == 0:
            producer.poll(0)
            print(f"Pushed {count} records...")
            
        # 2000 messages per second = 100 msgs / 0.05s
        if count % 100 == 0:
            time.sleep(0.05)
            
    producer.flush()
    print(f"Finished pushing {count} records to Kafka.")

if __name__ == "__main__":
    main()
