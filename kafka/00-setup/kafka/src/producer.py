from confluent_kafka import Consumer, Producer

from settings import get_env, load_env_file


load_env_file()

REMOTE_TOPIC = get_env("REMOTE_TOPIC", "product_view")
LOCAL_TOPIC = get_env("LOCAL_TOPIC", "product_view_local")

common_kafka_conf = {
    "security.protocol": get_env("KAFKA_SECURITY_PROTOCOL", "SASL_PLAINTEXT"),
    "sasl.mechanism": get_env("KAFKA_SASL_MECHANISM", "PLAIN"),
    "sasl.username": get_env("KAFKA_USERNAME", "kafka"),
    "sasl.password": get_env("KAFKA_PASSWORD"),
}

consumer_conf = {
    **common_kafka_conf,
    "bootstrap.servers": get_env("REMOTE_KAFKA_BOOTSTRAP_SERVERS"),
    "group.id": get_env("REMOTE_CONSUMER_GROUP_ID", "remote-consumer-group"),
    "auto.offset.reset": get_env("AUTO_OFFSET_RESET", "earliest"),
}

producer_conf = {
    **common_kafka_conf,
    "bootstrap.servers": get_env("LOCAL_KAFKA_BOOTSTRAP_SERVERS"),
}

consumer = Consumer(consumer_conf)
producer = Producer(producer_conf)

consumer.subscribe([REMOTE_TOPIC])


def delivery_report(err, msg):
    if err is not None:
        print(f"Delivery failed: {err}")
    else:
        print(
            f"Produced -> {msg.topic()} | "
            f"Partition={msg.partition()} | Offset={msg.offset()}"
        )


print("Listening remote Kafka...")

try:
    while True:
        msg = consumer.poll(1.0)

        if msg is None:
            continue

        if msg.error():
            print(msg.error())
            continue

        producer.produce(
            topic=LOCAL_TOPIC,
            key=msg.key(),
            value=msg.value(),
            callback=delivery_report,
        )

        producer.poll(0)

except KeyboardInterrupt:
    print("Stopping producer...")

finally:
    producer.flush()
    consumer.close()