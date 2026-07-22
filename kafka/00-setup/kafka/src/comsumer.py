import json

from settings import get_env, load_env_file

from confluent_kafka import Consumer
from pymongo import MongoClient

load_env_file()

TOPIC = get_env("LOCAL_TOPIC", "product_view_local")

client = MongoClient(get_env("MONGO_URI", "mongodb://localhost:27017"))

db = client[get_env("MONGO_DB_NAME", "kafka_db")]
collection = db[get_env("MONGO_COLLECTION_NAME", "product_view")]

conf = {
    "bootstrap.servers": get_env("LOCAL_KAFKA_BOOTSTRAP_SERVERS"),
    "security.protocol": get_env("KAFKA_SECURITY_PROTOCOL", "SASL_PLAINTEXT"),
    "sasl.mechanism": get_env("KAFKA_SASL_MECHANISM", "PLAIN"),
    "sasl.username": get_env("KAFKA_USERNAME", "kafka"),
    "sasl.password": get_env("KAFKA_PASSWORD"),
    "group.id": get_env("LOCAL_CONSUMER_GROUP_ID", "mongo-group"),
    "auto.offset.reset": get_env("AUTO_OFFSET_RESET", "earliest"),
}

consumer = Consumer(conf)
consumer.subscribe([TOPIC])

print("Waiting local messages...")

try:
    while True:

        msg = consumer.poll(1.0)

        if msg is None:
            continue

        if msg.error():
            print(msg.error())
            continue

        try:
            data = json.loads(msg.value().decode("utf-8"))
        except Exception:
            print("Invalid JSON")
            continue

        # collection.insert_one(data)

        # print("Saved to MongoDB")
        collection.replace_one(
            {"_id": data["_id"]},
            data,
            upsert=True
        )
        print("Saved/Updated MongoDB")

except KeyboardInterrupt:
    print("Stopping consumer...")

finally:
    consumer.close()
    
#save batchs (timeout=?)