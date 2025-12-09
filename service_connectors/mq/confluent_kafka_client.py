import json
import signal
import sys
import time
import logging
from typing import List, Dict, Optional
from enum import Enum
from dataclasses import dataclass

from confluent_kafka import Consumer, KafkaError, Message
from pydantic import BaseModel, ValidationError

"""
# pip install confluent-kafka pydantic
使用了 confluent-kafka（性能优于 kafka-python）
"""

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- 1. Model 层: 定义数据协议 ---

class ActionType(str, Enum):
    UPSERT = "upsert"  # 新增或更新
    DELETE = "delete"  # 删除

class FAQPayload(BaseModel):
    id: str
    question: str
    answer: Optional[str] = None
    # 可以包含其他元数据，如 category_id 等

class FAQMessage(BaseModel):
    """Kafka 消息体结构"""
    action: ActionType
    data: FAQPayload
    timestamp: int

# --- 2. Service 层: 业务逻辑抽象 ---

class VectorDBService:
    """模拟向量数据库服务 (如 Milvus/ES/Qdrant)"""
    
    def _generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        # 模拟调用 OpenAI 或本地模型
        return [[0.1] * 768 for _ in texts]

    def bulk_upsert(self, items: List[FAQPayload]):
        if not items:
            return
        
        # 1. 文本转向量
        questions = [item.question for item in items]
        vectors = self._generate_embeddings(questions)
        
        # 2. 写入数据库 (模拟)
        logger.info(f"正在向向量库 Upsert {len(items)} 条数据: {[i.id for i in items]}")
        # vector_db.upsert(ids=..., vectors=..., metadata=...)

    def bulk_delete(self, ids: List[str]):
        if not ids:
            return
        logger.info(f"正在从向量库 Delete {len(ids)} 条数据: {ids}")
        # vector_db.delete(ids=ids)

# --- 3. Consumer 层: 优雅的批处理消费者 ---

@dataclass
class BatchConfig:
    batch_size: int = 100        # 批次大小
    linger_ms: int = 1000        # 最大等待时间 (毫秒)

class FAQConsumer:
    def __init__(self, kafka_conf: Dict, topic: str, service: VectorDBService, config: BatchConfig):
        self.consumer = Consumer(kafka_conf)
        self.topic = topic
        self.service = service
        self.config = config
        self.running = True
        self.buffer: List[Message] = []
        self.last_flush_time = time.time()

        # 注册信号处理，实现优雅停机
        signal.signal(signal.SIGINT, self.shutdown)
        signal.signal(signal.SIGTERM, self.shutdown)

    def shutdown(self, signum, frame):
        logger.info("接收到停止信号，正在准备优雅停机...")
        self.running = False

    def _process_batch(self):
        """处理当前缓冲区的数据"""
        if not self.buffer:
            return

        upsert_list: List[FAQPayload] = []
        delete_list: List[str] = []
        
        # 1. 解析与校验
        valid_messages = []
        for msg in self.buffer:
            try:
                payload = json.loads(msg.value().decode('utf-8'))
                faq_msg = FAQMessage(**payload)
                
                if faq_msg.action == ActionType.UPSERT:
                    upsert_list.append(faq_msg.data)
                elif faq_msg.action == ActionType.DELETE:
                    delete_list.append(faq_msg.data.id)
                
                valid_messages.append(msg)
                
            except (json.JSONDecodeError, ValidationError) as e:
                logger.error(f"跳过无效消息: {e}, Raw: {msg.value()}")
                # 可以在这里发送到死信队列 (DLQ)

        # 2. 批量执行业务逻辑
        try:
            if upsert_list:
                self.service.bulk_upsert(upsert_list)
            if delete_list:
                self.service.bulk_delete(delete_list)
            
            # 3. 只有业务成功后，才提交 Offset
            # 提交这批消息中最后一条的 offset
            if valid_messages:
                self.consumer.commit(message=valid_messages[-1], asynchronous=False)
                logger.info(f"成功处理并提交 {len(valid_messages)} 条消息")

        except Exception as e:
            logger.critical(f"批处理写入数据库失败: {e}")
            # 策略：
            # 1. 无限重试 (保证数据一致性，但会阻塞)
            # 2. 抛出异常让进程重启
            # 3. 降级处理
            raise e
        finally:
            # 清空缓冲区
            self.buffer = []
            self.last_flush_time = time.time()

    def run(self):
        try:
            self.consumer.subscribe([self.topic])
            logger.info(f"开始监听 Topic: {self.topic}")

            while self.running:
                # 这里的 timeout 决定了轮询的频率，不要设太长
                msg = self.consumer.poll(timeout=1.0)

                if msg is None:
                    # 没有新消息，检查是否需要因超时而刷新缓冲区
                    if self.buffer and (time.time() - self.last_flush_time) * 1000 >= self.config.linger_ms:
                        self._process_batch()
                    continue

                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        continue
                    else:
                        logger.error(f"Kafka Error: {msg.error()}")
                        continue

                # 添加到缓冲区
                self.buffer.append(msg)

                # 检查是否达到批次大小
                if len(self.buffer) >= self.config.batch_size:
                    self._process_batch()

        except Exception as e:
            logger.error(f"消费者循环发生未捕获异常: {e}")
        finally:
            # 停机前的最后一次刷新
            if self.buffer:
                logger.info("停机前刷新剩余缓冲区...")
                self._process_batch()
            
            self.consumer.close()
            logger.info("消费者已关闭")

# --- 4. 入口 ---

if __name__ == "__main__":
    kafka_config = {
        'bootstrap.servers': 'localhost:9092',
        'group.id': 'faq_vector_indexer_v1',
        'auto.offset.reset': 'earliest',
        # 关键：关闭自动提交，改为手动控制
        'enable.auto.commit': False 
    }

    service = VectorDBService()
    # 配置：每 50 条消息 或 每 5 秒 刷新一次
    batch_config = BatchConfig(batch_size=50, linger_ms=5000)

    consumer = FAQConsumer(kafka_config, "faq_updates", service, batch_config)
    consumer.run()