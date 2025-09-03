# -*- coding: utf-8 -*-
import re
import numpy as np
import zhon
from scipy.optimize import linprog
import textdistance
from fuzzywuzzy import fuzz
import difflib
from difflib import SequenceMatcher

class TextSimilarityMatcher:
    """
    文本相似度计算和模糊匹配工具类
    整合了多种字符串相似度计算方法和向量相似度计算方法
    """

    """ ========================== 字符串相似度计算 ========================= """

    @staticmethod
    def hamming_sim(text1, text2):
        """
        计算两个字符串之间的汉明距离相似度
        
        Args:
            text1 (str): 第一个文本
            text2 (str): 第二个文本
            
        Returns:
            float: 汉明距离相似度 (0-1之间)
        """
        return textdistance.hamming.normalized_similarity(text1, text2)

    @staticmethod
    def levenshtein_sim(text1, text2):
        """
        计算两个字符串之间的编辑距离相似度
        
        Args:
            text1 (str): 第一个文本
            text2 (str): 第二个文本
            
        Returns:
            float: 编辑距离相似度 (0-1之间)
        """
        return textdistance.levenshtein.normalized_similarity(text1, text2)

    @staticmethod
    def jw_sim(text1, text2):
        """
        计算两个字符串之间的Jaro-Winkler距离相似度
        
        Args:
            text1 (str): 第一个文本
            text2 (str): 第二个文本
            
        Returns:
            float: Jaro-Winkler相似度 (0-1之间)
        """
        return textdistance.jaro_winkler(text1, text2)

    @staticmethod
    def jaccard_similarity(str_a, str_b):
        """
        计算两个字符串之间的Jaccard相似度
        
        Args:
            str_a (str): 第一个文本
            str_b (str): 第二个文本
            
        Returns:
            float: Jaccard相似度 (0-1之间)
        """
        set1 = set(str_a)
        set2 = set(str_b)
        if len(set1) == 0 or len(set2) == 0:
            return 0
        return len(set1 & set2) / float(len(set1 | set2))

    @staticmethod
    def cosine_string_sim(str_a, str_b):
        """
        计算两个字符串之间的余弦相似度
        
        Args:
            str_a (str): 第一个文本
            str_b (str): 第二个文本
            
        Returns:
            float: 余弦相似度 (0-1之间)
        """
        set1 = set(str_a)
        set2 = set(str_b)
        norm1 = len(set1) ** (1. / 2)
        norm2 = len(set2) ** (1. / 2)
        if norm1 == 0 or norm2 == 0:
            return 0
        return len(set1 & set2) / (norm1 * norm2)

    @staticmethod
    def word_weight_cos_sim(word_weight_a, word_weight_b):
        """
        计算带权重词向量的余弦相似度
        
        Args:
            word_weight_a (list): 词权重对列表，格式为[(word, weight), ...]
            word_weight_b (list): 词权重对列表，格式为[(word, weight), ...]
            
        Returns:
            float: 加权余弦相似度
        """
        word_weight_dict_a = {}
        word_weight_dict_b = {}
        
        for word, weight in word_weight_a:
            if word not in word_weight_dict_a:
                word_weight_dict_a[word] = 0.0
            word_weight_dict_a[word] += weight

        for word, weight in word_weight_b:
            if word not in word_weight_dict_b:
                word_weight_dict_b[word] = 0.0
            word_weight_dict_b[word] += weight

        norm_a = 0.0001
        norm_b = 0.0001

        for weight in word_weight_dict_a.values():
            norm_a += weight ** 2
        norm_a = norm_a ** (1. / 2)

        for weight in word_weight_dict_b.values():
            norm_b += weight ** 2
        norm_b = norm_b ** (1. / 2)

        product = 0.0
        for k in set(word_weight_dict_a.keys()) & set(word_weight_dict_b.keys()):
            product += word_weight_dict_a[k] * word_weight_dict_b[k]
        return product / (norm_a * norm_b)

    """ ========================== 模糊匹配方法 ========================= """

    @staticmethod
    def fuzz_match(text1, text2):
        """
        使用SequenceMatcher计算两个文本的相似度
        
        Args:
            text1 (str): 第一个文本
            text2 (str): 第二个文本
            
        Returns:
            float: 相似度 (0-1之间)
        """
        return difflib.SequenceMatcher(None, text1, text2).ratio()

    @staticmethod
    def fuzz_match_longest(large_string, query_string, threshold=0.86):
        """
        利用difflib计算差异工具找到最长匹配子串并计算相似度
        
        Args:
            large_string (str): 较长的文本
            query_string (str): 查询文本
            threshold (float): 相似度阈值
            
        Returns:
            tuple: (相似度, 匹配的子串)
        """
        s = difflib.SequenceMatcher(None, large_string, query_string)
        # 寻找最长连续匹配子字符串
        blocks = s.find_longest_match(0, len(large_string), 0, len(query_string))
        longest_match_substring = large_string[blocks[0]: blocks[0] + blocks[2]].strip()
        # 寻找最长非连续匹配子序列
        longest_match_subsequence = ''.join(large_string[i:i+n] for i, j, n in s.get_matching_blocks() if n)
        
        longest_matches = [longest_match_substring, longest_match_subsequence]
        scores = [textdistance.cosine.normalized_similarity(m, query_string) for m in longest_matches]
        max_id = np.argmax(scores)
        
        if scores[max_id] >= threshold:
            return scores[max_id], longest_matches[max_id]
        return 0, ''

    @staticmethod
    def calculate_overlap(text1, text2):
        """
        计算两个文本的字符级别重合度
        
        Args:
            text1 (str): 第一个文本
            text2 (str): 第二个文本
            
        Returns:
            tuple: (准确率, 召回率)
        """
        # 文本预处理
        text1 = text1.lower()
        text1 = re.sub("[{}]+".format(zhon.hanzi.punctuation), "", text1)
        text2 = text2.lower()
        text2 = re.sub("[{}]+".format(zhon.hanzi.punctuation), "", text2)

        s = SequenceMatcher(None, text1, text2)
        matches = sum(triple[-1] for triple in s.get_matching_blocks())
        length = len(text1) + len(text2)

        # 计算重合度
        p = (matches / len(text1)) if len(text1) > 0 else 0
        r = (matches / len(text2)) if len(text2) > 0 else 0

        return round(p, 5), round(r, 5)

    @staticmethod
    def calculate_word_overlap(text1, text2):
        """
        计算两个文本的词级别重合度
        
        Args:
            text1 (str): 第一个文本
            text2 (str): 第二个文本
            
        Returns:
            tuple: (准确率, 召回率)
        """
        # 分词
        sentence_words = set(text1)
        text_words = set(text2)

        # 移除文本中的标点符号
        text_words = {word.strip(zhon.hanzi.punctuation) for word in text_words}
        text_words = {word for word in text_words if word}
        sentence_words = {word.strip(zhon.hanzi.punctuation) for word in sentence_words}
        sentence_words = {word for word in sentence_words if word}

        # 计算交集
        intersection = sentence_words.intersection(text_words)

        # 计算重合度
        p = (len(intersection) / len(text1)) if len(text1) > 0 else 0
        r = (len(intersection) / len(text2)) if len(text2) > 0 else 0

        return round(p, 5), round(r, 5)

    """ ========================== 向量相似度计算 ========================= """

    @staticmethod
    def cosine_similarity_sklearn(matrix1, matrix2):
        """
        使用sklearn计算两个矩阵的余弦相似度
        
        Args:
            matrix1 (numpy.ndarray): 第一个矩阵
            matrix2 (numpy.ndarray): 第二个矩阵
            
        Returns:
            numpy.ndarray: 余弦相似度矩阵
        """
        from sklearn.metrics.pairwise import cosine_similarity
        return cosine_similarity(np.array(matrix1), np.array(matrix2))

    @staticmethod
    def cosine_similarity(matrix1, matrix2):
        """
        计算两个矩阵的余弦相似度
        
        Args:
            matrix1 (numpy.ndarray): 第一个矩阵
            matrix2 (numpy.ndarray): 第二个矩阵
            
        Returns:
            numpy.ndarray: 余弦相似度矩阵
        """
        dot_product = np.dot(matrix1, matrix2.T)
        norm1 = np.linalg.norm(matrix1, axis=1, keepdims=True)
        norm2 = np.linalg.norm(matrix2, axis=1, keepdims=True)
        return dot_product / (norm1 * norm2.T)

    @staticmethod
    def cosine_sim(vector_a, vector_b):
        """
        计算两个向量之间的余弦相似度
        
        Args:
            vector_a (numpy.ndarray): 向量a
            vector_b (numpy.ndarray): 向量b
            
        Returns:
            float: 余弦相似度 (0-1之间)
        """
        vector_a = np.mat(vector_a)
        vector_b = np.mat(vector_b)
        num = float(vector_a * vector_b.T)
        denom = np.linalg.norm(vector_a) * np.linalg.norm(vector_b)
        cos = num / denom
        sim = 0.5 + 0.5 * cos  # 修正余弦相似度到[0,1]区间
        return sim

    @staticmethod
    def corrected_cosine_sim(vector_a, vector_b):
        """
        计算两个向量之间的修正余弦相似度
        
        Args:
            vector_a (numpy.ndarray): 向量a
            vector_b (numpy.ndarray): 向量b
            
        Returns:
            float: 修正余弦相似度
        """
        dot_product = np.dot(vector_a, vector_b)
        norm_a = np.linalg.norm(vector_a)
        norm_b = np.linalg.norm(vector_b)
        if norm_a == 0 or norm_b == 0:
            return 0
        cosine_similarity = dot_product / (norm_a * norm_b)
        shorter_length = min(len(vector_a), len(vector_b))
        longer_length = max(len(vector_a), len(vector_b))
        corrected_similarity = cosine_similarity * (shorter_length / longer_length)
        return corrected_similarity

    @staticmethod
    def euclidean_distance(vec1, vec2):
        """
        计算两个向量之间的欧式距离相似度
        
        Args:
            vec1 (numpy.ndarray): 向量1
            vec2 (numpy.ndarray): 向量2
            
        Returns:
            float: 欧式距离相似度
        """
        return 1.0 / (1.0 + np.linalg.norm(vec1 - vec2, ord=2))

    @staticmethod
    def manhattan(vec1, vec2):
        """
        计算两个向量之间的曼哈顿距离
        
        Args:
            vec1 (numpy.ndarray): 向量1
            vec2 (numpy.ndarray): 向量2
            
        Returns:
            float: 曼哈顿距离
        """
        return np.linalg.norm(vec1 - vec2, ord=1)

    @staticmethod
    def pearson_sim(vec1, vec2):
        """
        计算两个向量之间的皮尔森相关系数
        
        Args:
            vec1 (numpy.ndarray): 向量1
            vec2 (numpy.ndarray): 向量2
            
        Returns:
            float: 皮尔森相关系数 (转换到0-1区间)
        """
        X = np.vstack([vec1, vec2])
        return 0.5 + 0.5 * np.corrcoef(X)[0][1]

    """ ========================== 高级距离计算 ========================= """

    @staticmethod
    def wasserstein_distance(p, q, D):
        """
        通过线性规划求Wasserstein距离
        
        Args:
            p (numpy.ndarray): 概率分布p, shape=[m]
            q (numpy.ndarray): 概率分布q, shape=[n]
            D (numpy.ndarray): 距离矩阵, shape=[m, n]
            
        Returns:
            float: Wasserstein距离
        """
        A_eq = []
        for i in range(len(p)):
            A = np.zeros_like(D)
            A[i, :] = 1
            A_eq.append(A.reshape(-1))
        for i in range(len(q)):
            A = np.zeros_like(D)
            A[:, i] = 1
            A_eq.append(A.reshape(-1))
        A_eq = np.array(A_eq)
        b_eq = np.concatenate([p, q])
        D = D.reshape(-1)
        result = linprog(D, A_eq=A_eq[:-1], b_eq=b_eq[:-1])
        return result.fun

    @staticmethod
    def word_mover_distance(x, y):
        """
        WMD（Word Mover's Distance）的参考实现
        
        Args:
            x (numpy.ndarray): 词向量矩阵, shape=[m,d]
            y (numpy.ndarray): 词向量矩阵, shape=[n,d]
            
        Returns:
            float: Word Mover's Distance
        """
        p = np.ones(x.shape[0]) / x.shape[0]
        q = np.ones(y.shape[0]) / y.shape[0]
        D = np.sqrt(np.square(x[:, None] - y[None, :]).mean(axis=2))
        return TextSimilarityMatcher.wasserstein_distance(p, q, D)

    @staticmethod
    def word_rotator_distance(x, y):
        """
        WRD（Word Rotator's Distance）的参考实现
        
        Args:
            x (numpy.ndarray): 词向量矩阵, shape=[m,d]
            y (numpy.ndarray): 词向量矩阵, shape=[n,d]
            
        Returns:
            float: Word Rotator's Distance
        """
        x_norm = (x ** 2).sum(axis=1, keepdims=True) ** 0.5
        y_norm = (y ** 2).sum(axis=1, keepdims=True) ** 0.5
        p = x_norm[:, 0] / x_norm.sum()
        q = y_norm[:, 0] / y_norm.sum()
        D = 1 - np.dot(x / x_norm, (y / y_norm).T)
        return TextSimilarityMatcher.wasserstein_distance(p, q, D)

    @staticmethod
    def word_rotator_similarity(x, y):
        """
        1 - WRD 相似度
        
        Args:
            x (numpy.ndarray): 词向量矩阵, shape=[m,d]
            y (numpy.ndarray): 词向量矩阵, shape=[n,d]
            
        Returns:
            float: Word Rotator's Similarity
        """
        return 1 - TextSimilarityMatcher.word_rotator_distance(x, y)


if __name__ == '__main__':

    # 计算编辑距离相似度
    similarity = TextSimilarityMatcher.levenshtein_sim("微信位置发我一下", "微信位置发给我")

    # 计算余弦相似度
    cos_sim = TextSimilarityMatcher.cosine_string_sim("你好世界", "你好")

    # 模糊匹配
    fuzz_sim = TextSimilarityMatcher.fuzz_match("微信位置发我一下", "微信位置发给我")
