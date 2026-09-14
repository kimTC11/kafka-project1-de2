import sys
sys.path.insert(0, "/spark/99-project")

from src.code_base.app import AppBuilder
from src.code_base.connectors import read_kafka_stream

app = AppBuilder('test-kafka').set_config('prod').build()

print("Testing Kafka connection using dynamic configs...")
df = read_kafka_stream(app.spark, app.config)

# Giới hạn chỉ kéo 10 dòng để test tránh tràn RAM (vì topic đang có 2.4 triệu dòng)
df = df.limit(10)

query = df.writeStream \
    .format("console") \
    .trigger(once=True) \
    .start()

query.awaitTermination()
print("Success! Read from Kafka without writing to DB.")
app.spark.stop()
