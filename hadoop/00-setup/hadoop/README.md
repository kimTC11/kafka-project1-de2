## Overview

Hướng dẫn này giúp bạn cài đặt một cụm Hadoop gồm các thành phần sau:

- HDFS: 1 namenode, 1 datanode
- YARN: 1 resource manager, 1 node manager

## 1. Build docker image

On Linux:

```
docker build -t unigap/hadoop:3.3.6 .
```

On Mac using this command:

```
docker build --build-arg ARCH=arm64 -t unigap/hadoop:3.3.6 .
```

## 2. Create network

```
docker network create streaming-network --driver bridge
```

## 3. Run the docker containers

Run the docker containers using docker-compose

```
docker compose up -d
```

The output should look like:

```
[+] Running 8/8
 ✔ Volume "hadoop_namenode_data"       Created                                                                 0.0s 
 ✔ Volume "hadoop_datanode1_data"        Created                                                                 0.0s 
 ✔ Volume "hadoop_resourcemanager_data"  Created                                                                 0.0s 
 ✔ Volume "hadoop_nodemanager1_data"     Created                                                                 0.0s 
 ✔ Container hadoop-datanode1-1          Started                                                                 0.3s 
 ✔ Container hadoop-nodemanager1-1       Started                                                                 0.3s 
 ✔ Container hadoop-namenode-1           Started                                                                 0.3s 
 ✔ Container hadoop-resourcemanager-1    Started                                                                 0.3s 
```

Check status of containers

```
docker compose ps
```

The output should look like:

```
NAME                       IMAGE                 COMMAND                  SERVICE           CREATED              STATUS              PORTS
hadoop-datanode1-1         unigap/hadoop:3.3.6   "hdfs datanode"          datanode1         About a minute ago   Up About a minute   8042/tcp, 8088/tcp, 9000/tcp, 9866-9868/tcp, 9870/tcp, 0.0.0.0:19864->9864/tcp
hadoop-namenode-1          unigap/hadoop:3.3.6   "/usr/local/bin/star…"   namenode          About a minute ago   Up About a minute   8042/tcp, 8088/tcp, 9000/tcp, 9864/tcp, 9866-9868/tcp, 0.0.0.0:9870->9870/tcp
hadoop-nodemanager1-1      unigap/hadoop:3.3.6   "yarn nodemanager"       nodemanager1      About a minute ago   Up About a minute   8088/tcp, 9000/tcp, 9864/tcp, 9866-9868/tcp, 9870/tcp, 0.0.0.0:18042->8042/tcp
hadoop-resourcemanager-1   unigap/hadoop:3.3.6   "yarn resourcemanager"   resourcemanager   About a minute ago   Up About a minute   8042/tcp, 9000/tcp, 9864/tcp, 9866-9868/tcp, 9870/tcp, 0.0.0.0:8088->8088/tcp
```

## 4. Create folder for spark user

Sử dụng lệnh sau để tạo folder `/user/spark` trên hdfs và phân quyền cho user `spark`. Thư mục này được sử dụng khi chạy
các job spark trên yarn

```
docker exec -ti hadoop-namenode-1 bash -c 'hdfs dfs -mkdir -p /user/spark && hdfs dfs -chown -R spark:spark /user/spark && hdfs dfs -ls /user/'
```

The output as below:

```
Found 1 items
drwxr-xr-x   - spark spark          0 2025-09-04 08:53 /user/spark
```

## 5. Accessing the UI

The Namenode UI can be accessed at [http://localhost:9870/](http://localhost:9870/) and the ResourceManager UI can be
accessed at [http://localhost:8088/](http://localhost:8088/)

## 5. Shutdown Cluster

The cluster can be shut down via:

```shell
docker compose down
```