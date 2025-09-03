import sys
import time
import datetime
import requests
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

import subprocess

"""定时任务脚本

任务框架APScheduler
APScheduler是Python的一个定时任务框架，用于执行周期或者定时任务，
可以基于日期、时间间隔，及类似于Linux上的定时任务crontab类型的定时任务；
该该框架不仅可以添加、删除定时任务，还可以将任务存储到数据库中，实现任务的持久化，使用起来非常方便。

安装方式：pip install apscheduler

apscheduler组件及简单说明：
1>triggers（触发器）：    触发器包含调度逻辑，每一个作业有它自己的触发器
2>job stores（作业存储）：用来存储被调度的作业，默认的作业存储器是简单地把作业任务保存在内存中,支持存储到MongoDB，Redis数据库中
3>executors（执行器）：   执行器用来执行定时任务，只是将需要执行的任务放在新的线程或者线程池中运行
4>schedulers（调度器）：  调度器是将其它部分联系在一起,对使用者提供接口，进行任务添加，设置，删除。

参考：https://blog.csdn.net/wsxx1020/article/details/78521564
"""


def scheduled_job():
    # 重启服务
    # loader = subprocess.Popen(["pkill", "-f", "crontab_retraining.py"])
    # returncode = loader.wait()  # 阻塞直至子进程完成
    print("获取【知识平台】QA数据对（通用&机器人），定时任务启动!")
    print(time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time())))
    loader = subprocess.Popen(["python", "get_crm_knowledge.py"])
    returncode = loader.wait()  # 阻塞直至子进程完成
    print(time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time())))
    print("【知识拉取】schedule完成!\n")

    print("获取【知识平台】车型数据，定时任务启动!")
    print(time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time())))
    loader = subprocess.Popen(["python", "get_car_type.py"])
    returncode = loader.wait()  # 阻塞直至子进程完成
    print(time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time())))
    print("【车型拉取】schedule完成!\n")


def scheduled_job2():
    print(time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time())))


def dojob():
    #创建调度器：BlockingScheduler 
    scheduler = BlockingScheduler()
    # # 添加定时任务，每5分钟执行一次
    # scheduler.add_job(scheduled_job, trigger=CronTrigger.from_crontab('*/5 * * * *'), id='knowledge accquire')
    # 添加定时任务，每天凌晨1点 trigger='cron' 
    scheduler.add_job(scheduled_job, trigger=CronTrigger.from_crontab('0 1 * * *'), id='knowledge accquire')
    scheduler.add_job(scheduled_job2, trigger=CronTrigger.from_crontab('10 1 * * *'), id='faiss update')

    # 启动调度器
    scheduler.start()


dojob()
