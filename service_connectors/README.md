# Connections 连接模块

Connections 是一个统一的连接管理模块，提供了各种常用服务的连接客户端，包括 Apollo 配置中心、数据库、消息队列、对象存储和 Redis 等。

## 模块结构

```
connections/
├── apollo/          # Apollo 配置中心客户端
├── db/              # 数据库连接客户端
├── mq/              # 消息队列客户端
├── oss/             # 对象存储服务客户端
└── redis/           # Redis 连接客户端
```

## 各模块详细介绍

### 1. Apollo 配置中心 (`apollo/`)

提供 Apollo 配置中心的客户端功能，支持配置的获取、监听和解密。

#### 主要功能
- 配置获取和管理
- 配置变更监听
- 配置解密功能
- 支持多环境配置

#### 使用示例
```python
from connections.apollo import UnifiedApolloConfig

# 直接初始化
apollo_manager = UnifiedApolloConfig(
    apollo_config={
        "uri": "http://localhost:8080",
        "app_id": "test-app",
        "cluster_name": "default",
        "token": "test-token",
        "name_space": "application"
    },
    env="sit"
)

# 获取配置
port = apollo_manager.getint("SERVER.port", 8080)
print(f"Server port: {port}")
```

### 2. 数据库连接 (`db/`)

提供数据库连接和 ORM 操作功能，支持 MySQL 等关系型数据库。

#### 主要功能
- SQLAlchemy 异步 ORM 支持
- 连接池管理
- CRUD 操作封装
- 事务管理
- 分页查询

#### 使用示例
```python
from connections.db import DBManager, SQLAlchemyManager

# 初始化数据库连接
db_client = SQLAlchemyManager(
    host="localhost",
    port=3306,
    user="root",
    password="password",
    db_name="test_db"
)
db_client.init_mysql_engine()

# 初始化 DB 管理器
DBManager.init_db_client(db_client)

# 使用 DB 管理器进行操作
async with DBManager.transaction() as session:
    user_manager = DBManager(session)
    # 查询数据
    user = await user_manager.query_by_id(1)
```

### 3. 消息队列 (`mq/`)

提供 Kafka 和 RabbitMQ 的客户端功能。

#### Kafka 客户端
```python
from connections.mq import kafka_service

# 初始化 Kafka 客户端
kafka_client = kafka_service(
    kafka_ip_list=["localhost:9092"],
    topics=["test_topic"]
)
```

#### RabbitMQ 客户端
```python
from connections.mq import RabbitMQClient

# 初始化 RabbitMQ 客户端
rabbitmq_client = RabbitMQClient(
    host="localhost",
    port=5672,
    username="guest",
    password="guest"
)

# 连接并发送消息
rabbitmq_client.connect()
rabbitmq_client.declare_queue("test_queue")
rabbitmq_client.publish_message("", "test_queue", {"message": "Hello World"})
```

### 4. 对象存储服务 (`oss/`)

提供阿里云 OSS 对象存储服务的客户端功能。

#### 主要功能
- 文件上传和下载
- 文件夹批量操作
- 进度显示

#### 使用示例
```python
from connections.oss import OssService

# 初始化 OSS 客户端
oss_client = OssService(
    access_key_id="your_access_key_id",
    access_key_secret="your_access_key_secret",
    endpoint="oss-cn-beijing.aliyuncs.com",
    bucket_name="your_bucket_name"
)

# 上传文件
oss_client.put_file("/local/path/file.txt", "remote/path/file.txt")
```

### 5. Redis 连接 (`redis/`)

提供 Redis 连接功能，支持普通连接和 Sentinel 高可用连接。

#### 主要功能
- Redis 普通连接
- Redis Sentinel 高可用连接
- 字符串和复杂数据结构操作
- 自动序列化/反序列化

#### 使用示例
```python
from connections.redis import UnifiedRedisUtils, RedisConfig

# 普通 Redis 连接
config = RedisConfig()
config.host = "localhost"
config.port = 6379
redis_client = UnifiedRedisUtils(config)

# 设置和获取值
redis_client.set("key", {"name": "test", "value": 123})
result = redis_client.get("key")
```

## 安装依赖

根据不同使用的模块，可能需要安装以下依赖：

```bash
# 基础依赖
pip install requests

# 数据库相关
pip install sqlalchemy pymysql aiomysql

# Kafka
pip install kafka-python

# RabbitMQ
pip install pika

# Redis
pip install redis

# OSS
pip install oss2

# Apollo 配置中心可能需要额外的加密库
pip install cryptography
```

## 使用建议

1. 在项目初始化时统一配置各连接客户端
2. 合理设置连接池大小和超时时间
3. 注意异常处理和资源释放
4. 敏感信息如密码、密钥等建议通过配置中心管理