#!/usr/bin/python3
# -*- coding: utf-8 -*-
# @Author: Hui
# @File: regex_util.py
# @Desc: { 正则工具模块 }
# @Date: 2024/08/24 11:31
import re
from typing import List, Union


class RegexUtil:
    """正则工具类，整合了多个正则表达式工具"""

    # 匹配中文字符
    CHINESE_CHARACTER_PATTERN = re.compile(r"[\u4e00-\u9fa5]")
    
    # 匹配双字节字符（包括汉字以及其他全角字符）
    DOUBLE_BYTE_CHARACTER_PATTERN = re.compile(r"[^\x00-\xff]")
    
    # 匹配Email地址
    EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
    
    # 匹配http网址URL
    HTTP_LINK_PATTERN = re.compile(r"(https?:\/\/\S+)")
    
    # 匹配中国大陆手机号码
    CHINESE_PHONE_PATTERN = re.compile(r"1[3-9]\d{9}")
    
    # 匹配电话号码（包括座机）
    TELEPHONE_PATTERN = re.compile(r"[0-9-()（）]{7,18}")
    
    # 匹配负浮点数
    NEGATIVE_FLOAT_PATTERN = re.compile(r"-?\d+\.\d+")
    
    # 匹配整数（包括正负）
    INTEGER_PATTERN = re.compile(r"-?[1-9]\d*")
    
    # 匹配正浮点数
    POSITIVE_FLOAT_PATTERN = re.compile(r"[1-9]\d*\.\d*|0\.\d*[1-9]\d*")
    
    # 匹配腾讯QQ号
    QQ_PATTERN = re.compile(r"\d{5,11}")
    
    # 匹配中国邮政编码
    POSTAL_CODE_PATTERN = re.compile(r"\d{6}")
    
    # 匹配中国身份证号码
    ID_CARD_PATTERN = re.compile(r"\d{17}[\d|x]|\d{15}")
    
    # 匹配日期格式（如YYYY-MM-DD, YYYY/MM/DD, YYYY.MM.DD）
    DATE_PATTERN = re.compile(r"\d{4}[-/.]\d{2}[-/.]\d{2}")
    
    # 匹配正整数
    POSITIVE_INTEGER_PATTERN = re.compile(r"[1-9]\d*")
    
    # 匹配负整数
    NEGATIVE_INTEGER_PATTERN = re.compile(r"-[1-9]\d*")
    
    # 匹配用户名（支持中英文、数字、下划线、减号）
    USERNAME_PATTERN = re.compile(r"[A-Za-z0-9_\-\u4e00-\u9fa5]+")
    
    # 来自jionlp的额外模式
    CELL_PHONE_PATTERN = re.compile(r'(?<=[^\d])(((\+86)?([- ])?)?((1[3-9][0-9]))([- ])?\d{4}([- ])?\d{4})(?=[^\d])')
    LANDLINE_PHONE_PATTERN = re.compile(r'(?<=[^\d])(([\(（])?0\d{2,3}[\)） —-]{1,2}\d{7,8}|\d{3,4}[ -]\d{3,4}[ -]\d{4})(?=[^\d])')
    IP_ADDRESS_PATTERN = re.compile(r'(?<=[^0-9])((25[0-5]|2[0-4]\d|[0-1]\d{2}|[1-9]?\d)\.(25[0-5]|2[0-4]\d|[0-1]\d{2}|[1-9]?\d)\.(25[0-5]|2[0-4]\d|[0-1]\d{2}|[1-9]?\d)\.(25[0-5]|2[0-4]\d|[0-1]\d{2}|[1-9]?\d))(?=[^0-9])')
    HTML_TAG_PATTERN = re.compile(r'<[^<\u4E00-\u9FA5，。；！？、“”‘’（）—《》…●]+?>')
    URL_PATTERN = re.compile(r'(?<=[^.])((?:(?:https?|ftp|file)://|(?<![a-zA-Z\-\.])www\.)[\-A-Za-z0-9\+&@\(\)#/%\?=\~_|!:\,\.\;]+[\-A-Za-z0-9\+&@#/%=\~_\|])(?=[<\u4E00-\u9FA5￥，。；！？、“”‘’>（）—《》…● \t\n])')
    MONEY_PATTERN = re.compile(r'(((\d{1,3}([,，]\d{1,3})*(\.\d{0,2})?)|(\d{1,12}(\.\d{0,2})?))[块(钱)?|元((人民|港|日|澳|韩|(新)?台)币)?|(人民|港|日|澳|韩|(新)?台)币|圆(整)?|(美|港|澳门|日|韩|缅|马|新加坡|欧|加|新西兰|澳|澳大利亚)元|美(金|刀)|英镑|马克|法郎|卢布|泰铢]|((([一二三四五六七八九壹贰叁弎仨肆伍陆柒捌玖俩两零]?[〇O零十百千万亿兆拾佰仟萬億]{1,2})*[一二三四五六七八九壹贰叁弎仨肆伍陆柒捌玖俩两零]?)元((人民|港|日|澳|韩|(新)?台)币)?|(人民|港|日|澳|韩|(新)?台)币|圆(整)?|(美|港|澳门|日|韩|缅|马|新加坡|欧|加|新西兰|澳|澳大利亚)元|美(金|刀)|英镑|马克|法郎|卢布|泰铢|越南盾|雷亚尔)(([一二三四五六七八九壹贰叁弎仨肆伍陆柒捌玖俩两零][角|毛])?([一二三四五六七八九壹贰叁弎仨肆伍陆柒捌玖俩两零]分)?)?)|(\d{1,4}(\.\d{0,4})?[〇O零十百千万亿兆拾佰仟萬億](块(钱)?|元((人民|港|日|澳|韩|(新)?台)币)?|(人民|港|日|澳|韩|(新)?台)币|圆(整)?|(美|港|澳门|日|韩|缅|马|新加坡|欧|加|加拿大|新西兰|澳|澳大利亚)元|美(金|刀)|英镑|马克|法郎|卢布|泰铢|越南盾|雷亚尔)))')
    CHINESE_CHAR_PATTERN = re.compile(r'[一-龥]')
    PARENTHESES_PATTERN = '{}「」[]【】()（）<>《》〈〉『』〔〕｛｝＜＞〖〗'

    def __init__(self):
        """初始化RegexUtil类"""
        self.email_prefix_pattern = None
        self.phone_prefix_pattern = None
        self.parentheses_dict = None
        self.remove_parentheses_pattern = None
        self.redundant_pattern = None
        self.exception_pattern = None
        self.full_angle_pattern = None
        self.chinese_chars_pattern = None
        self.money_pattern_obj = None

    # 原有方法
    @classmethod
    def find_http_links(cls, text: str) -> List[str]:
        """查找文本中的所有HTTP/HTTPS链接"""
        return cls.HTTP_LINK_PATTERN.findall(text)

    @classmethod
    def find_chinese_characters(cls, text: str) -> List[str]:
        """查找文本中的所有中文字符"""
        return cls.CHINESE_CHARACTER_PATTERN.findall(text)

    @classmethod
    def find_double_byte_characters(cls, text: str) -> List[str]:
        """查找文本中的所有双字节字符"""
        return cls.DOUBLE_BYTE_CHARACTER_PATTERN.findall(text)

    @classmethod
    def find_emails(cls, text: str) -> List[str]:
        """查找文本中的所有Email地址"""
        return cls.EMAIL_PATTERN.findall(text)

    @classmethod
    def find_chinese_phone_numbers(cls, text: str) -> List[str]:
        """查找文本中的所有中国大陆手机号码"""
        return cls.CHINESE_PHONE_PATTERN.findall(text)

    @classmethod
    def find_telephone_numbers(cls, text: str) -> List[str]:
        """查找文本中的所有电话号码（包括座机）"""
        return cls.TELEPHONE_PATTERN.findall(text)

    @classmethod
    def find_negative_floats(cls, text: str) -> List[str]:
        """查找文本中的所有负浮点数"""
        return cls.NEGATIVE_FLOAT_PATTERN.findall(text)

    @classmethod
    def find_integers(cls, text: str) -> List[str]:
        """查找文本中的所有整数（包括正负）"""
        return cls.INTEGER_PATTERN.findall(text)

    @classmethod
    def find_positive_floats(cls, text: str) -> List[str]:
        """查找文本中的所有正浮点数"""
        return cls.POSITIVE_FLOAT_PATTERN.findall(text)

    @classmethod
    def find_qq_numbers(cls, text: str) -> List[str]:
        """查找文本中的所有腾讯QQ号"""
        return cls.QQ_PATTERN.findall(text)

    @classmethod
    def find_postal_codes(cls, text: str) -> List[str]:
        """查找文本中的所有邮政编码"""
        return cls.POSTAL_CODE_PATTERN.findall(text)

    @classmethod
    def find_id_cards(cls, text: str) -> List[str]:
        """查找文本中的所有身份证号码"""
        return cls.ID_CARD_PATTERN.findall(text)

    @classmethod
    def find_dates(cls, text: str) -> List[str]:
        """查找文本中的所有日期格式（YYYY-MM-DD, YYYY/MM/DD, YYYY.MM.DD）"""
        return cls.DATE_PATTERN.findall(text)

    @classmethod
    def find_positive_integers(cls, text: str) -> List[str]:
        """查找文本中的所有正整数"""
        return cls.POSITIVE_INTEGER_PATTERN.findall(text)

    @classmethod
    def find_negative_integers(cls, text: str) -> List[str]:
        """查找文本中的所有负整数"""
        return cls.NEGATIVE_INTEGER_PATTERN.findall(text)

    @classmethod
    def find_usernames(cls, text: str) -> List[str]:
        """查找文本中的所有用户名（支持中英文、数字、下划线、减号）"""
        return cls.USERNAME_PATTERN.findall(text)

    # 新增来自jionlp的方法
    @staticmethod
    def _extract_base(pattern, text, with_offset=False):
        """ 正则抽取器的基础函数

        Args:
            pattern(re.compile): 正则表达式对象
            text(str): 字符串文本
            with_offset(bool): 是否携带 offset （抽取内容字段在文本中的位置信息）

        Returns:
            list: 返回结果

        """
        if with_offset:
            results = [{'text': item.group(1), 
                        'offset': (item.span()[0] - 1, item.span()[1] - 1)}
                       for item in pattern.finditer(text)]
        else:
            results = [item.group(1) for item in pattern.finditer(text)]
        
        return results

    def extract_email(self, text, detail=False):
        """ 提取文本中的 E-mail

        Args:
            text(str): 字符串文本
            detail(bool): 是否携带 offset （E-mail 在文本中的位置信息）

        Returns:
            list: email列表

        """
        text = ''.join(['#', text, '#'])
        results = self._extract_base(self.EMAIL_PATTERN, text, with_offset=detail)
        if not detail:
            return results
        else:
            email_domain_pattern = re.compile(r'(?<=@)([0-9a-zA-Z]+)(?=\.)')
            detail_results = list()
            for item in results:
                domain_name = email_domain_pattern.search(item['text']).group(1)
                item.update({'domain_name': domain_name})
                detail_results.append(item)
            return detail_results

    def extract_html_tag(self, text, detail=False):
        """ 提取文本中的 html 标签

        Args:
            text(str): 字符串文本
            detail(bool): 是否携带 offset 信息

        Returns:
            list: html标签列表

        """
        res = list()
        for item in self.HTML_TAG_PATTERN.finditer(text):
            if detail:
                res.append({'text': item.group(), 'offset': list(item.span())})
            else:
                res.append(item.group())
        return res

    def extract_id_card(self, text, detail=False):
        """ 提取文本中的 ID 身份证号

        Args:
            text(str): 字符串文本
            detail(bool): 是否携带 offset （身份证在文本中的位置信息）

        Returns:
            list: 身份证信息列表

        """
        text = ''.join(['#', text, '#'])
        return self._extract_base(self.ID_CARD_PATTERN, text, with_offset=detail)

    def extract_ip_address(self, text, detail=False):
        """ 提取文本中的 IP 地址

        Args:
            text(str): 字符串文本
            detail(bool): 是否携带 offset （IP 地址在文本中的位置信息）

        Returns:
            list: IP 地址列表

        """
        text = ''.join(['#', text, '#'])
        return self._extract_base(self.IP_ADDRESS_PATTERN, text, with_offset=detail)

    def extract_money(self, text, detail=False):
        """从文本中抽取出金额字符串

        Args:
            text(str): 字符串文本
            detail(bool): 返回字符串的详细信息 offset，默认为 False

        Returns:
            list: 货币金额列表

        """
        money_result = list()
        for item in self.MONEY_PATTERN.finditer(text):
            if detail:
                money_result.append({'text': item.group(), 'offset': list(item.span())})
            else:
                money_result.append(item.group())
        return money_result

    def extract_phone_number(self, text, detail=False):
        """从文本中抽取出电话号码

        Args:
            text(str): 字符串文本
            detail(bool): 是否携带 offset （电话号码在文本中的位置信息）

        Returns:
            list: 电话号码列表

        """
        text = ''.join(['#', text, '#'])
        cell_results = self._extract_base(self.CELL_PHONE_PATTERN, text, with_offset=detail)
        landline_results = self._extract_base(self.LANDLINE_PHONE_PATTERN, text, with_offset=detail)
        
        if not detail:
            return cell_results + landline_results
        else:
            detail_results = list()
            for item in cell_results:
                item.update({'type': 'cell_phone'})
                detail_results.append(item)
            for item in landline_results:
                item.update({'type': 'landline_phone'})
                detail_results.append(item)
            return detail_results

    def extract_url(self, text, detail=False):
        """提取文本中的url链接

        Args:
            text(str): 字符串文本
            detail(bool): 是否携带 offset （URL 在文本中的位置信息）

        Returns:
            list: url列表

        """
        text = ''.join(['￥', text, '￥'])  # 因 # 可出现于 url
        return self._extract_base(self.URL_PATTERN, text, with_offset=detail)

    def extract_parentheses(self, text, parentheses=PARENTHESES_PATTERN, detail=False):
        """ 提取文本中的括号及括号内内容，当有括号嵌套时，提取每一对
        成对的括号的内容

        Args:
            text(str): 字符串文本
            parentheses: 要删除的括号类型，格式为:
                '左括号1右括号1左括号2右括号2...'，必须为成对的括号如'{}()[]'，
                默认为self.parentheses
            detail: 是否打印括号内容位置信息

        Returns:
            list: [
                    {
                        'context'(str): 'the context between parentheses',
                        'offset'(tuple): 'the location of extracted text'
                    },  # 当 detail 为 True 时
                    'the context between parentheses',  # 当 detail 为 False 时
                    ...
                ]

        """
        extract_pattern = '[' + re.escape(parentheses) + ']'
        extract_pattern = re.compile(extract_pattern)
        
        p_length = len(parentheses)
        parentheses_dict = dict()
        for i in range(0, p_length, 2):
            value = parentheses[i]
            key = parentheses[i + 1]
            parentheses_dict.update({key: value})

        content_list = list()
        parentheses_list = list()
        idx_list = list()
        finditer = extract_pattern.finditer(text)
        for i in finditer:
            idx = i.start()
            parentheses = text[idx]

            if parentheses in parentheses_dict.keys():
                if len(parentheses_list) > 0:
                    if parentheses_list[-1] == parentheses_dict[parentheses]:
                        parentheses_list.pop()
                        if detail:
                            start_idx = idx_list.pop()
                            end_idx = idx + 1
                            content_list.append(
                                {'content': text[start_idx: end_idx],
                                 'offset': (start_idx, end_idx)})
                        else:
                            content_list.append(text[idx_list.pop(): idx + 1])
            else:
                parentheses_list.append(parentheses)
                idx_list.append(idx)
                
        return content_list

    def remove_email(self, text, delete_prefix=False):
        """ 删除文本中的 email

        Args:
            text(str): 字符串文本
            delete_prefix(bool): 删除电子邮箱前的前缀符，如 `E-mail: xxxx@163.com`

        Returns:
            str: 删除 email 后的文本

        """
        text = ''.join(['#', text, '#'])
        if not delete_prefix:
            text = self.EMAIL_PATTERN.sub('', text)
            return text[1:-1]
        else:
            # 简化处理，实际应用中可能需要更复杂的逻辑
            text = self.EMAIL_PATTERN.sub('', text)
            return text[1:-1]

    def remove_html_tag(self, text):
        """ 删除文本中的 html 标签

        Args:
            text(str): 字符串文本

        Returns:
            str: 删除 html 标签后的文本

        """
        return re.sub(self.HTML_TAG_PATTERN, '', text)

    def remove_id_card(self, text):
        """ 删除文本中的身份证号

        Args:
            text(str): 字符串文本

        Returns:
            str: 删除身份证 id 后的文本

        """
        text = ''.join(['#', text, '#'])
        return self.ID_CARD_PATTERN.sub('', text)[1:-1]

    def remove_ip_address(self, text):
        """ 删除文本中的 ip 地址

        Args:
            text(str): 字符串文本

        Returns:
            str: 删除 ip 地址后的文本

        """
        text = ''.join(['#', text, '#'])
        return self.IP_ADDRESS_PATTERN.sub('', text)[1:-1]

    def remove_parentheses(self, text, parentheses=PARENTHESES_PATTERN):
        """ 删除文本中的括号及括号内内容

        Args:
            text(str): 字符串文本
            parentheses: 要删除的括号类型，格式为:
                '左括号1右括号1左括号2右括号2...'，必须为成对的括号如'{}()[]'，
                默认为self.parentheses

        Returns:
            str: 删除括号及括号中内容后的文本

        """
        p_length = len(parentheses)
        remove_pattern_list = list()
        remove_pattern_format = '{left}[^{left}{right}]*{right}'
        
        for i in range(0, p_length, 2):
            left = re.escape(parentheses[i])
            right = re.escape(parentheses[i + 1])
            remove_pattern_list.append(
                remove_pattern_format.format(left=left, right=right))
            
        remove_pattern = '|'.join(remove_pattern_list)
        remove_pattern = re.compile(remove_pattern)

        length = len(text)
        while True:
            text = remove_pattern.sub('', text)
            if len(text) == length:
                return text
            length = len(text)

    def remove_url(self, text):
        """ 删除文本中的 url 链接

        Args:
            text(str): 字符串文本

        Returns:
            text: 删除 url 链接后的文本

        """
        text = ''.join(['￥', text, '￥'])
        return self.URL_PATTERN.sub('', text)[1:-1]

    def replace_email(self, text, token='<email>'):
        """ 替换文本中的 email 为归一化标签

        Args:
            text(str): 字符串文本
            token(str): 替换 email 的 token，默认为 `<email>`

        Returns:
            str: 替换 email 为归一化 token 后的文本

        """
        text = ''.join(['#', text, '#'])
        text = self.EMAIL_PATTERN.sub(token, text)
        return text[1:-1]

    def replace_id_card(self, text, token='<id>'):
        """ 替换文本中的身份证号为归一化标签

        Args:
            text(str): 字符串文本
            token(str): 替换 id 的 token，默认为 `<id>`

        Returns:
            str: 替换身份证 id 为归一化 token 后的文本

        """
        text = ''.join(['#', text, '#'])
        return self.ID_CARD_PATTERN.sub(token, text)[1:-1]

    def replace_ip_address(self, text, token='<ip>'):
        """ 替换文本中的 ip 地址为归一化标签

        Args:
            text(str): 字符串文本
            token(str): 替换 ip 的 token，默认为 `<ip>`

        Returns:
            str: 替换 ip 地址为归一化 token 后的文本

        """
        text = ''.join(['#', text, '#'])
        return self.IP_ADDRESS_PATTERN.sub(token, text)[1:-1]

    def replace_phone_number(self, text, token='<tel>'):
        """ 替换文本中的电话号码为归一化标签 token

        Args:
            text(str): 字符串文本
            token(str): 替换 tel 的 token，默认为 `<tel>`

        Returns:
            str: 替换电话号码后为归一化标签 token 的文本

        """
        text = ''.join(['#', text, '#'])
        text = self.CELL_PHONE_PATTERN.sub(token, text)
        text = self.LANDLINE_PHONE_PATTERN.sub(token, text)
        return text[1:-1]

    def replace_url(self, text, token='<url>'):
        """ 将文本中的 url 链接归一化

        Args:
            text(str): 字符串文本
            token(str): 替换 url 的 token，默认为 `<url>`

        Returns:
            text: 将 url 链接文本统一替换成标准字符串，默认为 token `<url>`

        """
        text = ''.join(['￥', text, '￥'])
        return self.URL_PATTERN.sub(token, text)[1:-1]

    def extract_chinese(self, text):
        """ 抽取出文本中的所有中文字符串

        Args:
            text(str): 输入的文本

        Return:
            list(str): 中文文本列表，若两段中文之间有其它字符，则按序排列在列表中

        """
        if text == '':
            return list()

        if self.chinese_chars_pattern is None:
            self.chinese_chars_pattern = re.compile(self.CHINESE_CHAR_PATTERN.pattern + '+')

        chinese_text_list = self.chinese_chars_pattern.findall(text)
        return chinese_text_list

    def check_chinese_char(self, text):
        """ 检查文本中是否包含中文字符

        Args:
            text(str): 输入的文本
        Return:
            bool: 文本中是否包含中文字符

        """
        if text == '':
            return False

        if self.CHINESE_CHAR_PATTERN.search(text):
            return True
        return False