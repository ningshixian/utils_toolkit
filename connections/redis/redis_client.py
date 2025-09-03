import os
import json
import redis
from datetime import timedelta
from typing import Optional, Union, Any
from redis import Redis, ConnectionPool
from redis import asyncio as aioredis
from redis.sentinel import Sentinel


class RedisConfig(object):
    """
    Redis配置类
    """
    host = "localhost"
    port = 6379
    username = None
    password = None
    database = 0
    max_connections = 100


class UnifiedRedisUtils(object):
    """
    统一的Redis工具类，支持普通连接和Sentinel连接
    """

    def __init__(self, config: RedisConfig = None, sentinel_config: dict = None):
        """
        初始化Redis连接
        
        Args:
            config: RedisConfig对象，用于普通Redis连接
            sentinel_config: Sentinel配置字典，用于高可用连接
        """
        self.redis_pool = None
        self.redis_connection = None
        self.sentinel = None
        self.master = None
        self.slave = None
        
        if sentinel_config:
            self._init_sentinel(sentinel_config)
        else:
            self._init_redis(config or RedisConfig())
    
    def _init_redis(self, config: RedisConfig):
        """初始化普通Redis连接
        
        Args:
            async_client (bool): 是否使用异步客户端，默认为 False（同步客户端）
            host (str): Redis 服务器的主机名，默认为 'localhost'
            port (int): Redis 服务器的端口，默认为 6379
            db (int): 要连接的数据库编号，默认为 0
            password (Optional[str]): 密码可选
            max_connections (Optional[int]): 最大连接数。默认为 None（不限制连接数）
            **kwargs: 传递给 Redis 客户端的其他参数
        """
        self.redis_pool = ConnectionPool(
            host=config.host,
            port=config.port,
            max_connections=config.max_connections,
            username=config.username,
            password=config.password,
            db=config.database,
        )
        # self.redis_connection = aioredis.Redis(connection_pool=self.redis_pool)
        self.redis_connection = Redis(connection_pool=self.redis_pool)
    
    def _init_sentinel(self, sentinel_config: dict):
        """初始化Sentinel连接"""
        # 获取 redis sentinel ip 信息
        sentinel_list = []
        for sentinel_ip in sentinel_config["redis_sentinel_list"]:
            ip, port = sentinel_ip.split(":")
            sentinel_list.append((ip, int(port)))

        # 加载 redis sentinel
        self.sentinel = Sentinel(
            sentinel_list,
            min_other_sentinels=0,
            sentinel_kwargs={
                "password": sentinel_config["redis_password"]
            },
        )

        # 初始化 master
        self.master = self.sentinel.master_for(
            sentinel_config["sentinel_master"],
            db=0,
            password=sentinel_config["redis_password"],
            decode_responses=True,
        )

        # 初始化 slave
        self.slave = self.sentinel.slave_for(
            sentinel_config["sentinel_master"],
            db=0,
            password=sentinel_config["redis_password"],
            decode_responses=True,
        )

        # 使用master进行写的操作,使用slave进行读的操作
        self.master.ping()
        self.slave.ping()
    
    def get_redis_client(self):
        """获取Redis客户端"""
        if self.sentinel:
            return self
        return self.redis_connection
    
    def get(self, key: str) -> Any:
        """获取键值"""
        if self.sentinel:
            val = self.slave.get(key)
            return json.loads(val) if val else None
        else:
            value = self.redis_connection.get(key)
            if value:
                if isinstance(value, bytes):
                    value = value.decode('utf-8')
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value
            return None
    
    def set(self, key: str, val: Any, ex: Optional[int] = 2*24*60*60) -> bool:
        """设置键值对
        
        Args:
            key: 键
            val: 值
            ex: 过期时间(秒)，默认2天
        """
        if self.sentinel:
            return self.master.set(
                key, json.dumps(val, ensure_ascii=False), ex=ex
            )
        else:
            if isinstance(val, (dict, list)):
                val = json.dumps(val, ensure_ascii=False)
            return self.redis_connection.set(key, val, ex=ex)
    
    def delete(self, key: str) -> int:
        """删除键"""
        if self.sentinel:
            return self.master.delete(key)
        else:
            return self.redis_connection.delete(key)
    
    def set_string(self, key: str, value: str, ex: Optional[int] = None) -> bool:
        """设置字符串值"""
        if self.sentinel:
            return self.master.set(key, value, ex=ex)
        else:
            return self.redis_connection.set(key, value, ex=ex)
    
    def get_string(self, key: str) -> Optional[str]:
        """获取字符串值"""
        if self.sentinel:
            value = self.slave.get(key)
        else:
            value = self.redis_connection.get(key)
            
        if value:
            return value.decode('utf-8') if isinstance(value, bytes) else value
        return None
    
    def expire(self, key: str, ex: int) -> bool:
        """设置过期时间"""
        if self.sentinel:
            return self.master.expire(key, ex)
        else:
            return self.redis_connection.expire(key, ex)


# 使用示例
if __name__ == "__main__":
    # 普通Redis连接
    redis_utils = UnifiedRedisUtils()
    redis_utils.set('test_key', {'name': 'test', 'value': 123})
    result = redis_utils.get('test_key')
    print(result)
    
    # Sentinel连接示例（需要实际配置）
    # sentinel_config = {
    #     "redis_sentinel_list": ["localhost:16379"],
    #     "sentinel_master": "mymaster",
    #     "redis_password": "password",
    # }
    # sentinel_utils = UnifiedRedisUtils(sentinel_config=sentinel_config)
    # sentinel_utils.set('test_sentinel_key', 'sentinel_value')
    # result = sentinel_utils.get('test_sentinel_key')
    # print(result)