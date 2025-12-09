# -*- coding: utf-8 -*-
"""
RabbitMQ 连接处理模块

提供 RabbitMQ 的生产者和消费者功能，支持消息的发送和接收。
"""

import json
import logging
from typing import Optional, Callable, Any, Dict, Union
import pika
from pika.adapters.blocking_connection import BlockingChannel, BlockingConnection
from pika.channel import Channel
from pika.connection import Connection
from pika.frame import Method
from pika.spec import Basic, BasicProperties


class RabbitMQClient:
    """RabbitMQ 客户端类，提供生产者和消费者功能"""

    def __init__(self, host: str = "localhost", port: int = 5672, username: str = "guest", 
                 password: str = "guest", virtual_host: str = "/", heartbeat: int = 600):
        """
        初始化 RabbitMQ 客户端
        
        Args:
            host: RabbitMQ 服务器地址
            port: RabbitMQ 服务器端口
            username: 用户名
            password: 密码
            virtual_host: 虚拟主机
            heartbeat: 心跳间隔（秒）
        """
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.virtual_host = virtual_host
        self.heartbeat = heartbeat
        
        self.connection: Optional[BlockingConnection] = None
        self.channel: Optional[BlockingChannel] = None
        self.logger = logging.getLogger(__name__)
        
    def connect(self) -> None:
        """建立 RabbitMQ 连接"""
        try:
            credentials = pika.PlainCredentials(self.username, self.password)
            parameters = pika.ConnectionParameters(
                host=self.host,
                port=self.port,
                virtual_host=self.virtual_host,
                credentials=credentials,
                heartbeat=self.heartbeat
            )
            self.connection = pika.BlockingConnection(parameters)
            self.channel = self.connection.channel()
            self.logger.info(f"成功连接到 RabbitMQ 服务器 {self.host}:{self.port}")
        except Exception as e:
            self.logger.error(f"连接 RabbitMQ 失败: {e}")
            raise
    
    def disconnect(self) -> None:
        """断开 RabbitMQ 连接"""
        try:
            if self.connection and not self.connection.is_closed:
                self.connection.close()
                self.logger.info("已断开 RabbitMQ 连接")
        except Exception as e:
            self.logger.error(f"断开 RabbitMQ 连接时出错: {e}")
    
    def declare_queue(self, queue_name: str, durable: bool = True) -> Method:
        """
        声明队列
        
        Args:
            queue_name: 队列名称
            durable: 是否持久化
            
        Returns:
            队列声明的结果
        """
        if not self.channel:
            self.connect()
        if self.channel:
            return self.channel.queue_declare(queue=queue_name, durable=durable)
        raise RuntimeError("Channel not initialized")
    
    def declare_exchange(self, exchange_name: str, exchange_type: str = "direct", 
                        durable: bool = True) -> Method:
        """
        声明交换机
        
        Args:
            exchange_name: 交换机名称
            exchange_type: 交换机类型 (direct, fanout, topic, headers)
            durable: 是否持久化
            
        Returns:
            交换机声明的结果
        """
        if not self.channel:
            self.connect()
        if self.channel:
            return self.channel.exchange_declare(
                exchange=exchange_name, 
                exchange_type=exchange_type, 
                durable=durable
            )
        raise RuntimeError("Channel not initialized")
    
    def bind_queue(self, queue_name: str, exchange_name: str, routing_key: str = "") -> Method:
        """
        绑定队列到交换机
        
        Args:
            queue_name: 队列名称
            exchange_name: 交换机名称
            routing_key: 路由键
            
        Returns:
            绑定结果
        """
        if not self.channel:
            self.connect()
        if self.channel:
            return self.channel.queue_bind(
                queue=queue_name, 
                exchange=exchange_name, 
                routing_key=routing_key
            )
        raise RuntimeError("Channel not initialized")
    
    def publish_message(self, exchange_name: str, routing_key: str, message: Union[str, dict], 
                       properties: Optional[BasicProperties] = None) -> None:
        """
        发布消息
        
        Args:
            exchange_name: 交换机名称
            routing_key: 路由键
            message: 消息内容（字符串或字典）
            properties: 消息属性
        """
        if not self.channel:
            self.connect()
            
        if not self.channel:
            raise RuntimeError("Channel not initialized")
            
        # 如果消息是字典，转换为 JSON 字符串
        if isinstance(message, dict):
            message = json.dumps(message, ensure_ascii=False)
            
        # 默认属性：持久化消息
        if properties is None:
            properties = BasicProperties(delivery_mode=2)  # 消息持久化
            
        self.channel.basic_publish(
            exchange=exchange_name,
            routing_key=routing_key,
            body=message,
            properties=properties
        )
        self.logger.debug(f"消息已发布到交换机 {exchange_name}，路由键 {routing_key}")
    
    def consume_messages(self, queue_name: str, callback: Callable[[Channel, Basic.Deliver, BasicProperties, bytes], None], 
                         auto_ack: bool = False) -> None:
        """
        消费消息
        
        Args:
            queue_name: 队列名称
            callback: 回调函数，处理接收到的消息
            auto_ack: 是否自动确认消息
        """
        if not self.channel:
            self.connect()
            
        if not self.channel:
            raise RuntimeError("Channel not initialized")
            
        self.channel.basic_consume(
            queue=queue_name,
            on_message_callback=callback,
            auto_ack=auto_ack
        )
        
        self.logger.info(f"开始消费队列 {queue_name} 的消息")
        try:
            self.channel.start_consuming()
        except KeyboardInterrupt:
            self.logger.info("中断消息消费")
            self.channel.stop_consuming()
        except Exception as e:
            self.logger.error(f"消息消费出错: {e}")
            self.channel.stop_consuming()


# 使用示例
def example_callback(ch: Channel, method: Basic.Deliver, properties: BasicProperties, body: bytes) -> None:
    """示例回调函数"""
    try:
        message = json.loads(body.decode('utf-8'))
        print(f"收到消息: {message}")
        # 处理消息...
        ch.basic_ack(delivery_tag=method.delivery_tag)  # 手动确认消息
    except Exception as e:
        print(f"处理消息时出错: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)  # 消息重新入队


if __name__ == "__main__":
    # 示例：发送消息
    try:
        # 创建客户端并连接
        client = RabbitMQClient(host="localhost", port=5672)
        client.connect()
        
        # 声明队列和交换机
        client.declare_queue("test_queue")
        client.declare_exchange("test_exchange")
        client.bind_queue("test_queue", "test_exchange", "test_routing_key")
        
        # 发送消息
        message = {"hello": "world", "timestamp": "2023-01-01 12:00:00"}
        client.publish_message("test_exchange", "test_routing_key", message)
        
        # 断开连接
        client.disconnect()
        
        print("消息发送完成")
    except Exception as e:
        print(f"示例执行出错: {e}")