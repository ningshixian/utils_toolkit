import os
from locust import HttpUser,TaskSet,task,between, FastHttpUser
import json

"""
python3 -m locust -f locustin.py --host="https://lpai-inference.inner.chj.cloud/inference/enterpris-smartbusiness/dialogue-faq-service2"
"""


#1、编写任务类
class locustTask(TaskSet):
    # # 循环100次
    # @task(100)
    # def user_list(self):
    #     url = "/test/user_order_list&app=4&pf=android"
    #     header = {
    #         'Accept-Encoding': 'gzip, deflate',
    #         'Content-Type': 'application/json;charset=UTF-8',
    #         "Cookie": "1234567"
    #     }
    #     r = self.client.get(url, headers=header)
    #     # print("user_list:", r)

    @task    #编写普通函数，加上@task注解
    def my_task(self):
        post_url = "/recommend"
        header = {
            'Content-Type': 'application/json;charset=UTF-8',
        }
        # data1 = {
        #     "text": "收音机怎么调台",
        #     "top_n": 5,
        #     "search_strategy":"hybrid",
        #     "exclude_team": [],
        #     "query_extend": False,
        #     "car_type": []
        # }
        data1 = {
            "text": "充电桩安装",
            "ticketCode": "CI24051407019",
            "carType": "理想one",
            "message": [
            ]
        }
        r = self.client.post(url=post_url, headers=header, json=data1)
        if r.status_code == 200:
            print("成功")
        else:
            print("失败")
        # res = r.json()
        # print(res)
        # print(r.url)
        # print(r.headers)


#2、编写用户类，继承HttpUser
class WebsiteUser(FastHttpUser):
    # wait between 0.5 and 3 seconds after each task
    wait_time = between(0.5, 3)
    host = "https://lpai-inference.inner.chj.cloud/inference/enterpris-smartbusiness/dialogue-faq-service2"
    tasks = [locustTask]


if __name__ == '__main__':
    # 单机压测
    # --headless表示使用没有UI界面的方式运行，-u表示总用户数，-r表示每秒增加的用户数，-t表示测试运行时间，--html是输出测试报告
    os.system('python3 -m locust -f locustin.py --headless -u 20 -r 2 -t 0h2m --html=./报告名.html')

    # 分布式压测
    # 使用多台主机时需指明主从机器，--master表示作为主机使用，--worker表示作为从机使用

    # # brew install siege
    # command = """
    # siege -r 200 -c 20 -T 'application/json' 'https://lpai-inference.inner.chj.cloud/inference/enterpris-smartbusiness/dialogue-faq-service2/recommend POST </Users/ningshixian/Desktop/param2.json'
    # """
    # os.system(command)

    # APIFOX
