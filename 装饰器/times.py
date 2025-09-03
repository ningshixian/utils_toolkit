import time
import datetime
import secrets
import string


# 计算代码运行时间 → 解决方案：使用 time 模块或装饰器。
def timing_decorator(func):
    """一个简单的计时装饰器"""
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        elapsed_time = end_time - start_time
        print(f"函数 {func.__name__} 运行耗时: {elapsed_time:.4f} 秒")
        return result
    return wrapper

# # 使用示例：在要计时的函数上加上 @timing_decorator 即可
# @timing_decorator
# def example_function():
#     time.sleep(1)

# example_function()


def get_current_date():
    """获取今日日期
    格式: '20171213'
    """
    return time.strftime("%Y%m%d")

def get_current_timestamp():
    """获取当前时间戳
    格式: 1524032735404
    """
    return int(round(time.time() * 1000))

def get_current_time():
    """获取当前时间
    :return: 时间类型
    """
    return datetime.datetime.now()


def weekofmonth(date):
    """当前天是当月中的第几周
    :param date:
    :return:第几周
    """
    end=int(date.strftime('%W'))
    start=int(datetime.datetime(date.year,date.month,1).strftime('%W'))
    return end-start

def formatTime(timestamp):
    """格式化时间戳
    格式: 2017-12-13 16:32:30
    """
    time_local = time.localtime(timestamp / 1000)
    return time.strftime("%Y-%m-%d %H:%M:%S", time_local)

def get_time():
    """获取当前时间
    => 格式: '2017-12-13 16:32:30'
    """
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

def get_time_before(days=0,hours=0,minutes=0,seconds=0,microseconds=0):
    """获取时间偏移数据
    :param days:
    :param hours:
    :param minutes:
    :param seconds:
    :param microseconds:
    :return: 获取当前时间戳=> 格式: '2017-12-13 16:32:30'
    """
    res = datetime.datetime.now() - datetime.timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds, microseconds=microseconds)
    return res
