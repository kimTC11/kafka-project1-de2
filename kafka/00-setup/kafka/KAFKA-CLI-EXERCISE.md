# Kafka CLI Exercise

## Muc tieu

- Tao mot topic co 3 partitions.
- Dung command line de chay 1 producer va gui messages vao topic.
- Dung command line de chay consumer doc messages tu topic.
- Kiem tra consumer group tren giao dien AKHQ.
- Ghi lai ket qua va so sanh voi ly thuyet.

## Moi truong

- Kafka cluster duoc chay bang `docker compose` trong thu muc nay.
- AKHQ mo tai `http://localhost:8180`.
- Tai khoan dang nhap:
  - username: `admin`
  - password: `Unigap@2024`

## 1. Khoi dong he thong

```shell
docker network create streaming-network --driver bridge
docker compose up -d
docker compose ps
```

Neu muon xem log:

```shell
docker compose logs kafka-0 -f -n 100
```

## 2. Vao container Kafka

```shell
docker exec -ti kafka-0 bash
```

## 3. Tao topic 3 partitions

Chay lenh sau ben trong container `kafka-0`:

```shell
kafka-topics --create \
  --topic lab-topic-3p \
  --bootstrap-server kafka-0:29092,kafka-1:29092,kafka-2:29092 \
  --partitions 3 \
  --replication-factor 3
```

Kiem tra lai topic:

```shell
kafka-topics --describe \
  --topic lab-topic-3p \
  --bootstrap-server kafka-0:29092,kafka-1:29092,kafka-2:29092
```

## 4. Chay producer

Mo mot terminal trong container va chay producer:

```shell
kafka-console-producer \
  --producer.config /etc/kafka/producer.properties \
  --bootstrap-server kafka-0:29092,kafka-1:29092,kafka-2:29092 \
  --topic lab-topic-3p
```

Nhap thu mot vai message, vi du:

```text
message-1
message-2
message-3
message-4
message-5
```

## 5. Kich ban consumer 1: 1 consumer

Mo mot terminal khac va chay 1 consumer:

```shell
kafka-console-consumer \
  --consumer.config /etc/kafka/consumer.properties \
  --bootstrap-server kafka-0:29092,kafka-1:29092,kafka-2:29092 \
  --topic lab-topic-3p \
  --group lab-group-1 \
  --from-beginning
```

Luu y: `--group` va `group.id` trong `/etc/kafka/consumer.properties` phai trung nhau. Neu file config dang co `group.id=test-consumer-group`, hay doi file config cho khop voi `lab-group-1` hoac bo `--group` khoi lenh.

Ghi nhan:

- So luong consumer active trong group: 1
- Mot consumer se doc tat ca message cua group
- Neu topic co 3 partitions, 1 consumer van co the doc het tat ca partitions

## 6. Kich ban consumer 2: 2 consumers

Mo them mot terminal va chay consumer thu 2 cung group:

```shell
kafka-console-consumer \
  --consumer.config /etc/kafka/consumer.properties \
  --bootstrap-server kafka-0:29092,kafka-1:29092,kafka-2:29092 \
  --topic lab-topic-3p \
  --group lab-group-2 \
  --from-beginning
```

Ghi nhan:

- So luong consumer active trong group: 2
- Kafka phan phoi partitions cho tung consumer trong cung group
- Neu so consumer it hon so partition, moi consumer co the nhan nhieu hon 1 partition
- Neu 1 consumer nhan hang doi partition nhieu hon, no van doc du lieu dung theo thu tu trong tung partition

## 7. Kiem tra tren AKHQ

Truy cap:

```text
http://localhost:8180
```

Vao phan consumer group de kiem tra:

- Ten group
- So consumer dang ket noi
- So partition da duoc assign
- Offset hien tai cua group
- Trang thai rebalance neu co

## 8. Danh sach anh can chup

- Man hinh tao topic thanh cong.
- Man hinh producer dang nhap message.
- Man hinh consumer voi 1 consumer.
- Man hinh consumer voi 2 consumers.
- Man hinh consumer group tren AKHQ.

## 9. Mau ghi chu ket qua

### Scenario 1: 1 consumer

- Topic: `lab-topic-3p`
- Group: `lab-group-1`
- So consumer: 1
- So partition: 3
- Ket qua quan sat: ____________________
- Nhan xet: ____________________

### Scenario 2: 2 consumers

- Topic: `lab-topic-3p`
- Group: `lab-group-2`
- So consumer: 2
- So partition: 3
- Ket qua quan sat: ____________________
- Nhan xet: ____________________

## 10. So sanh voi ly thuyet

- Mot consumer trong mot group co the doc nhieu partition.
- Neu so consumer nho hon so partition, mot so consumer se doc nhieu partition hon.
- Consumer group giup chia tai va dam bao message trong cung partition duoc xu ly theo thu tu.
- AKHQ giup kiem tra nhanh group state, assignment va offset.

## 11. Ket luan

Sau khi lam xong, ban can co:

- Topic da tao thanh cong voi 3 partitions.
- Producer da gui message thanh cong.
- Consumer da doc message thanh cong trong ca 2 kich ban.
- Anh chup man hinh va note so sanh ket qua voi ly thuyet.
