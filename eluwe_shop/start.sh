#!/bin/bash

# Create order network
# docker network create order-net

# Creating database, order, and redis volume
docker volume create mysql_data 
docker volume create order_data
docker volume create order_redis_data

# Running the order database
docker run -d --name mysql-db --net order-net -e MYSQL_ROOT_PASSWORD=root123 -e MYSQL_DATABASE=ordersdb -v mysql_data:/var/lib/mysql mysql:8
docker run -d --name redis-cache --net order-net -v order_redis_data:/data redis:7


# Build App
docker build -t order-tracker:stable .

# Run App
docker run -d --name order-api --net order-net -e DB_HOST=mysql-db -e DB_USER=root -e DB_PASS=root123 -e DB_NAME=ordersdb \
    -e REDIS_HOST=redis-cache -p 3017:5000 -v order_data:/app order-tracker:stable


# Test App
# curl http://67.167.244.232:3017/
docker logs -f order-api

