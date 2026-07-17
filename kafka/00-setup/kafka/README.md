# Kafka to MongoDB Pipeline

This project builds a Python data pipeline in two stages:

1. Read data from a provided Kafka source and produce it into a local Kafka topic.
2. Consume data from that local topic and store it into MongoDB.

## Goal

The assignment requires the application to:

- Read data from an existing Kafka source.
- Publish the data into a topic in the local Kafka cluster created by this project.
- Read data from the local topic and store it in MongoDB.
- Provide source code on GitHub and working execution results.

## Architecture

- `src/producer.py`: reads messages from the source Kafka and produces them to `product_view_local`.
- `src/comsumer.py`: consumes messages from `product_view_local` and upserts them into MongoDB.
- `src/settings.py`: loads environment variables from `.env`.
- `.env`: stores all Kafka and MongoDB configuration values.

```mermaid
flowchart LR
	A[Source Kafka] --> B[src/producer.py]
	B --> C[Local topic: product_view_local]
	C --> D[src/comsumer.py]
	D --> E[MongoDB]
	C --> F[AKHQ]
```

## Tech Stack

- Python 3.11+
- confluent-kafka
- pymongo
- Docker Compose
- AKHQ

## Environment Configuration

The `.env` file contains the key runtime values:

```env
REMOTE_KAFKA_BOOTSTRAP_SERVERS=46.202.167.130:9094
LOCAL_KAFKA_BOOTSTRAP_SERVERS=localhost:9094,localhost:9194,localhost:9294

KAFKA_SECURITY_PROTOCOL=SASL_PLAINTEXT
KAFKA_SASL_MECHANISM=PLAIN
KAFKA_USERNAME=kafka
KAFKA_PASSWORD=UnigapKafka@2024

REMOTE_TOPIC=product_view
LOCAL_TOPIC=product_view_local

REMOTE_CONSUMER_GROUP_ID=remote-consumer-group
LOCAL_CONSUMER_GROUP_ID=mongo-group
AUTO_OFFSET_RESET=earliest

MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=kafka_db
MONGO_COLLECTION_NAME=product_view
```

If you want a template, copy `.example.env` to `.env`.

## Project Structure

```text
.
├── CONFIGURATION.md
├── KAFKA-CLI-EXERCISE.md
├── README.md
├── docker-compose.yml
├── pyproject.toml
├── .env
├── .example.env
├── config/
│   └── kafka/
│       └── kafka_server_jaas.conf
└── src/
	├── producer.py
	├── comsumer.py
	└── settings.py
```

## How to Run

### 1. Create the Kafka network

```shell
docker network create streaming-network --driver bridge
```

### 2. Start Kafka cluster and AKHQ

```shell
docker compose up -d
```

### 3. Check the status

```shell
docker compose ps
docker compose logs kafka-0 -f -n 100
```

### 4. Run the producer

```shell
uv run src/producer.py
```

### 5. Run the consumer

```shell
uv run src/comsumer.py
```

## Data Flow

### Producer

`src/producer.py` does the following:

- Listens to the source Kafka.
- Receives messages from the source topic `product_view`.
- Produces messages into the local topic `product_view_local`.

### Consumer

`src/comsumer.py` does the following:

- Consumes messages from the local topic `product_view_local`.
- Parses JSON payloads.
- Upserts records into MongoDB using the `_id` field.

## Input Data

The input message is a JSON object describing a product detail view, with fields such as:

- `_id`
- `time_stamp`
- `ip`
- `user_agent`
- `resolution`
- `user_id_db`
- `device_id`
- `api_version`
- `store_id`
- `local_time`
- `current_url`
- `referrer_url`
- `email_address`
- `recommendation`
- `collection`
- `product_id`

## MongoDB Storage

The data is written to:

- Database: `kafka_db`
- Collection: `product_view`

If `_id` already exists, the application updates the existing record using `replace_one(..., upsert=True)`.

## Verification

### On AKHQ

Open:

```text
http://localhost:8180
```

Login:

- username: `admin`
- password: `Unigap@2024`

When everything is running correctly, you should see:

- The `product_view_local` topic has data.
- The `mongo-group` consumer group is active.
- Lag decreases as the consumer catches up.

### On MongoDB

Check the `kafka_db` database and the `product_view` collection to confirm the data was stored.

## Current Status

The latest screenshot shows:

- The `product_view_local` topic has received data.
- The `mongo-group` consumer group still has lag.
- The pipeline is partially complete and needs to continue until all data is written to MongoDB.

## Notes

- The file name `comsumer.py` is kept as-is to match the current codebase.
- If you want to rename it to `consumer.py`, you must update the run commands and related imports.
- The actual data in Kafka and MongoDB may differ depending on when the pipeline is running and the latency of the source system.

## Related Files

- [CONFIGURATION.md](CONFIGURATION.md)
- [KAFKA-CLI-EXERCISE.md](KAFKA-CLI-EXERCISE.md)

