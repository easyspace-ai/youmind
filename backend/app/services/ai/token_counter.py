"""Token 计数器 - 智能估算 Token 消耗"""
import re
from typing import Union


class TokenCounter:
    """
    Token 计数器
    
    根据语言混合度动态调整估算系数：
    - 中文为主：1.5 字符/token
    - 混合文本：2.0 字符/token  
    - 英文为主：3.5 字符/token
    """
    
    # 不同语言的估算系数（字符数/token）
    COEFFICIENTS = {
        'chinese': 1.5,
        'mixed': 2.0,
        'english': 3.5,
    }
    
    @staticmethod
    def count_chinese_chars(text: str) -> int:
        """统计中文字符数"""
        return len(re.findall(r'[\u4e00-\u9fff]', text))
    
    @staticmethod
    def count_english_words(text: str) -> int:
        """统计英文单词数"""
        return len(re.findall(r'\b[a-zA-Z]+\b', text))
    
    @classmethod
    def detect_language(cls, text: str) -> str:
        """
        检测文本主要语言
        
        Returns:
            'chinese': 中文为主
            'english': 英文为主
            'mixed': 混合文本
        """
        chinese_count = cls.count_chinese_chars(text)
        english_count = cls.count_english_words(text)
        
        if chinese_count == 0 and english_count == 0:
            return 'mixed'
        
        total = chinese_count + english_count
        if total == 0:
            return 'mixed'
            
        chinese_ratio = chinese_count / total
        
        if chinese_ratio >= 0.6:
            return 'chinese'
        elif chinese_ratio <= 0.3:
            return 'english'
        else:
            return 'mixed'
    
    @classmethod
    def estimate_tokens(cls, text: Union[str, list]) -> int:
        """
        估算文本的 token 数
        
        Args:
            text: 字符串或字符串列表
            
        Returns:
            估算的 token 数，最少为 1
        """
        if isinstance(text, list):
            text = ''.join(str(t) for t in text)
        
        if not text:
            return 0
        
        language = cls.detect_language(text)
        coefficient = cls.COEFFICIENTS[language]
        
        # 保守估算，确保不会低估
        estimated = len(text) / coefficient
        
        return max(1, int(estimated))
    
    @classmethod
    def estimate_message_tokens(cls, messages: list) -> int:
        """
        估算消息列表的总 token 数
        
        Args:
            messages: 消息字典列表，每个包含 role 和 content
            
        Returns:
            总 token 数
        """
        total = 0
        for msg in messages:
            content = msg.get('content', '')
            total += cls.estimate_tokens(content)
            # 每条消息额外消耗约 4 tokens（role + 格式）
            total += 4
        return total
