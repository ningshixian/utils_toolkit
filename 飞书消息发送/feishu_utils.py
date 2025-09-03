#!/usr/bin/env python3
# -*- coding: utf-8 -*-


import json
import requests
import logging
from ..constants import const



class FeishuTalk():
    """飞书群消息推送代码"""
    def __init__(self):
        # webhook 地址
        self.webhook_url = 'https://open.feishu.cn/open-apis/bot/v2/hook/...'
    # 发送文本消息
    def send_text_message(self, content):
        headers = {
            "Content-Type": "application/json; charset=utf-8",
        }
        payload_message = {
            "msg_type": "text",
            "content": {
                # 直接推送内容
                "text": content
                # @ 所有人 <at user_id="all">所有人</at>
                # "text": content + "<at user_id=\"all\">test</at>"  
            }
        }
        response = requests.post(url=self.webhook_url, data=json.dumps(payload_message), headers=headers)
        return response.text

# content = "生活不止眼前的苟且，还有救火队员随时的报道! 测试描述"
# ret = FeishuTalk().send_text_message(content)
# print(ret)


def dingding(content, url):
    """钉钉-告警推送"""
    header = {
        "Content-Type": "application/json",
        "Charset": "UTF-8"
    }
    msg = {
        "msgtype": "markdown",  # "text"
        "markdown": {
            "title":"钉钉报警", # 发消息时必须得带有"报警"关键词
            "text": content
        },
        "at": {"atMobiles": [""], "isAtAll": False},
    }
    # 对请求的数据进行json封装
    message_json = json.dumps(msg)
    try:
        res = requests.post(url=url, data=message_json, headers=header).json()
    except Exception as e:
        print(e)
    if res["errcode"] == 0:
        print("发送钉钉成功！")
    else:
        print("发送钉钉失败!", res)


# # 钉钉推送消息
# content = "你好，我是消息推送"
# dd_url = "https://oapi.dingtalk.com/robot/send?access_token=b76ce9429362c7697d34db88d32176ff1b6682286362af82c53fa18394d91ba5"
# dingding(content, dd_url)


def get_access_token():
    """
    获取access token（每次执行操作都需要指定access token）
    :return: 获取到的access token
    :example：get_access_token()
    """
    request_dict = {constants.ACCESS_TOKEN_APP_ID: constants.ALARM_APP_ID,
                    constants.ACCESS_TOKEN_APP_SECRET: constants.ALARM_APP_SECRET}
    request_str = json.dumps(request_dict)
    response = requests.post(constants.ACCESS_TOKEN_URL, request_str)
    response_json = json.loads(response.content)
    if response_json[constants.RESPONSE_CODE] == 0 and constants.RESPONSE_ACCESS_TOKEN in response_json:
        logging.info('get_access_token get response: {}'.format(response_json))
        return response_json[constants.RESPONSE_ACCESS_TOKEN]


def generate_chat(chat_name: str):
    """
    创建飞书群聊
    :param chat_name: 指定要创建群的名称，如：0906线上报错解决群
    :return: 创建完成的群的ID
    :example：generate_chat('diet_bot线上问题解决1群')
    """
    access_token = get_access_token()
    if not access_token:
        logging.error('generate_chat got a invalid access_token.')
        return
    logging.info('generate_chat get an access token {}'.format(access_token))
    header = {constants.GENERATE_CHAT_HEADER_AUTHOR: constants.GENERATE_CHAT_HEADER_AUTHOR_PREFIX + access_token,
              constants.GENERATE_CHAT_HEADER_CONTENT_TYPE: constants.GENERATE_CHAT_HEADER_CONTENT_TYPE_VAL}
    request_dict = {constants.GENERATE_CHAT_AVATAR: constants.GENERATE_CHAT_AVATAR_VAL,
                    constants.GENERATE_CHAT_BOT_ID_LIST: constants.GENERATE_CHAT_BOT_ID_LIST_VAL,
                    constants.GENERATE_CHAT_MODE: constants.GENERATE_CHAT_MODE_VAL,
                    constants.GENERATE_CHAT_TYPE: constants.GENERATE_CHAT_TYPE_VAL,
                    constants.GENERATE_CHAT_DESCRIPTION: constants.GENERATE_CHAT_DESCRIPTION_VAL,
                    constants.GENERATE_CHAT_EXTERNAL: False,
                    constants.GENERATE_CHAT_NAMES: {constants.GENERATE_CHAT_NAMES_ZH_CN: chat_name}}
    request_str = json.dumps(request_dict)
    response = requests.post(constants.GENERATE_CHAT_URL, request_str, headers=header)
    response_json = json.loads(response.content)
    if response_json[constants.RESPONSE_CODE] == 0 and constants.RESPONSE_DATA in response_json and \
            constants.RESPONSE_CHAT_ID in response_json[constants.RESPONSE_DATA]:
        logging.info('generate_chat get response: {}'.format(response_json))
        return response_json[constants.RESPONSE_DATA][constants.RESPONSE_CHAT_ID]


def get_chat_id():
    access_token = get_access_token()
    if not access_token:
        logging.error('generate_chat got a invalid access_token.')
        return
    logging.info('generate_chat get an access token {}'.format(access_token))
    header = {constants.GENERATE_CHAT_HEADER_AUTHOR: constants.GENERATE_CHAT_HEADER_AUTHOR_PREFIX + access_token,
              constants.GENERATE_CHAT_HEADER_CONTENT_TYPE: constants.GENERATE_CHAT_HEADER_CONTENT_TYPE_VAL}
    resp = requests.get(constants.GENERATE_CHAT_INFO_URL, headers=header)
    response_json = json.loads(resp.content)
    return response_json[constants.RESPONSE_DATA][constants.RESPONSE_ITEMS][constants.COMMON_FIRST_MEMBER][
        constants.RESPONSE_CHAT_ID]


def get_open_id_by_phone(phone_number_list: list):
    """
    根据研发人员手机号获取其open_id
    :param phone_number_list: 研发人员手机号码list（飞书注册手机号）
    :return: 返回以mobile为key，open_id为value的dict组成的list，示例：
             [{'mobile': '13011096726', 'user_id': 'ou_0b46f623a02d971060903a8b677450cf'}]
    :example：get_open_id_by_phone(['13011096726', '18201660895'])
    """
    access_token = get_access_token()
    if not access_token:
        logging.error('get_open_id_by_phone got a invalid access_token.')
        return
    logging.info('get_open_id_by_phone get an access token {}'.format(access_token))
    header = {constants.GENERATE_CHAT_HEADER_AUTHOR: constants.GENERATE_CHAT_HEADER_AUTHOR_PREFIX + access_token,
              constants.GENERATE_CHAT_HEADER_CONTENT_TYPE: constants.GENERATE_CHAT_HEADER_CONTENT_TYPE_VAL}
    request_dict = {constants.GET_OPEN_ID_MOBILES_LIST: phone_number_list}
    request_str = json.dumps(request_dict)
    response = requests.post(constants.OPEN_ID_GET_URL, request_str, headers=header)
    response_json = json.loads(response.content)
    if response_json[constants.RESPONSE_CODE] == 0 and constants.RESPONSE_DATA in response_json and \
            constants.RESPONSE_USER_LIST in response_json[constants.RESPONSE_DATA]:
        return response_json[constants.RESPONSE_DATA][constants.RESPONSE_USER_LIST]


def add_member_to_chat(chat_id: str, member_list=constants.ALL_USER_LIST):
    """
    将相关研发人员加入创建的飞书群
    :param chat_id: 群ID（创建群方法返回值）
    :param member_list: 要拉入群的研发人员open_id（目前diet_bot相关研发人员的open_id已经加入constants，如 USER_ID_ZHANG_PENG）
    :return: 是否拉群成功标志（True/False）
    :example: add_member_to_chat(chat_id_info, [constants.USER_ID_ZHANG_PENG])
    """
    access_token = get_access_token()
    if not access_token:
        logging.error('add_member_to_chat got a invalid access_token.')
        return False
    logging.info('add_member_to_chat get an access token {}'.format(access_token))
    header = {constants.GENERATE_CHAT_HEADER_AUTHOR: constants.GENERATE_CHAT_HEADER_AUTHOR_PREFIX + access_token,
              constants.GENERATE_CHAT_HEADER_CONTENT_TYPE: constants.GENERATE_CHAT_HEADER_CONTENT_TYPE_VAL}
    request_dict = {constants.CHAT_MEMBERS_LIST: member_list}
    request_str = json.dumps(request_dict)
    response = requests.post(constants.ADD_MEMBER_TO_CHAT_URL_PREFIX + chat_id +
                             constants.ADD_MEMBER_TO_CHAT_URL_SUFFIX,
                             request_str, headers=header)
    response_json = json.loads(response.content)
    if response_json[constants.RESPONSE_CODE] == 0:
        logging.info('add_member_to_chat get response: {}'.format(response_json))
        return True
    return False


def __at_info_format(at_user_id_list):
    """
    根据传入的研发人员open_id输出@格式字符串
    :param at_user_id_list: 要在消息中@的研发人员open_id（目前diet_bot相关研发人员的open_id已经加入constants，如 USER_ID_ZHANG_PENG）
    :return: 格式化@字符串
    :example：__at_info_format([constants.USER_ID_ZHANG_PENG, constants.USER_ID_YI_WEN])
    """
    if not at_user_id_list:
        return ''
    at_info_str = ''
    for user_id in at_user_id_list:
        at_info_str += constants.MESSAGE_SEND_AT_PREFIX + user_id + constants.MESSAGE_SEND_AT_SUFFIX
    return at_info_str


def send_message_to_user(receive_type: str, receive_id: str, content: str, at_user_id_list=None):
    """
    向飞书用户/群发送消息
    :param receive_type: 接受对象为群还是研发人员（constants中已经定义，
                         MESSAGE_SEND_RECEIVER_TYPE_CHAT为群，MESSAGE_SEND_RECEIVER_TYPE_USER为研发人员）
    :param receive_id: 接受对象的id（群则传入chat_id，研发人员则传入open_id）
    :param content: 消息内容
    :param at_user_id_list: 要在消息中@的对象list
    :return: 是否发送消息成功标志（True/False）
    :example: send_message_to_user(constants.MESSAGE_SEND_RECEIVER_TYPE_CHAT, 'oc_fa90941bf99411130730da5fb5ad74fe',
                              '线上服务异常，请尽快解决', [constants.USER_ID_ZHANG_PENG, constants.USER_ID_YI_WEN])
    """
    access_token = get_access_token()
    if not access_token:
        logging.error('send_message_to_user got a invalid access_token.')
        return False
    logging.info('send_message_to_user get an access token {}'.format(access_token))
    header = {constants.GENERATE_CHAT_HEADER_AUTHOR: constants.GENERATE_CHAT_HEADER_AUTHOR_PREFIX + access_token,
              constants.GENERATE_CHAT_HEADER_CONTENT_TYPE: constants.GENERATE_CHAT_HEADER_CONTENT_TYPE_VAL}
    at_info_str = __at_info_format(at_user_id_list)
    request_dict = {constants.MESSAGE_SEND_CONTENT: constants.MESSAGE_SEND_CONTENT_PREFIX + content + at_info_str +
                    constants.MESSAGE_SEND_CONTENT_SUFFIX,
                    constants.MESSAGE_SEND_TYPE: constants.MESSAGE_SEND_TYPE_VAL,
                    constants.MESSAGE_SEND_RECEIVE_ID: receive_id}
    request_str = json.dumps(request_dict)
    response = requests.post(constants.MESSAGE_SEND_URL_PREFIX + receive_type, request_str, headers=header)
    response_json = json.loads(response.content)
    if response_json[constants.RESPONSE_CODE] == 0:
        logging.info('send_message_to_user get response: {}'.format(response_json))
        message_id = response_json[constants.RESPONSE_DATA][constants.RESPONSE_MESSAGE_ID]
        return True, message_id
    return False, None


def send_urgent_message(message_id):
    """
    飞书消息加急
    :param message_id: 要进行加急的 message id
    """
    access_token = get_access_token()
    if not access_token:
        logging.error('send_urgent_message got a invalid access_token.')
        return False
    logging.info('send_urgent_message get an access token {}'.format(access_token))
    header = {constants.GENERATE_CHAT_HEADER_AUTHOR: constants.GENERATE_CHAT_HEADER_AUTHOR_PREFIX + access_token,
              constants.GENERATE_CHAT_HEADER_CONTENT_TYPE: constants.GENERATE_CHAT_HEADER_CONTENT_TYPE_VAL}
    request_dict = {constants.RESPONSE_USER_ID_LIST: constants.ALL_USER_LIST}
    request_str = json.dumps(request_dict)
    url = constants.URGENT_URL + message_id + constants.URGENT_URL_SUFFIX
    response = requests.post(url, request_str,
                             headers=header)
    response_json = json.loads(response.content)
    if response_json[constants.RESPONSE_CODE] == 0:
        logging.info('send_urgent_message get response: {}'.format(response_json))
        return True
    return False


def alarm_pipeline(message):
    """
    飞书群报警Pipeline
    :param message: 报警消息
    """
    chat_id = get_chat_id()
    flag, m_id = send_message_to_user(constants.MESSAGE_SEND_RECEIVER_TYPE_CHAT, chat_id, message)
    return flag


if __name__ == '__main__':
    # chat_id = generate_chat('CallCenter 问题解决群')
    # add_member_to_chat(chat_id)
    # chat_id = get_chat_id()
    # flag, m_id = send_message_to_user(constants.MESSAGE_SEND_RECEIVER_TYPE_CHAT, chat_id, '服务异常报警测试')
    send_urgent_message('om_608efadb2958aa5af21fced585d17ddb')

    # user_info = get_open_id_by_phone([13011096726])
    # user_id = user_info[0]['user_id']
    # send_message_to_user(constants.MESSAGE_SEND_RECEIVER_TYPE_USER, user_id, '你好')
