# -*- coding: utf-8 -*-
"""
消息队列连接模块
"""
from .kafka_client import kafka_service
from .rabbitmq_client import RabbitMQClient

__all__ = ["kafka_service", "RabbitMQClient"]