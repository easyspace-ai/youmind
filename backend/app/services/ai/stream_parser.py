"""流式响应解析器 - 兼容多种 SSE 格式"""
import json
import re
from typing import Optional, Dict, Any, Generator


class StreamParser:
    """
    流式响应解析器
    
    支持格式：
    - OpenAI / OpenRouter 标准格式
    - AnythingLLM 自定义格式
    """
    
    @staticmethod
    def parse_sse_line(line: str) -> Optional[Dict[str, Any]]:
        """
        解析单行 SSE 数据
        
        Args:
            line: SSE 数据行（可能包含 "data: " 前缀）
            
        Returns:
            解析后的字典，或 None（如果是 [DONE] 或空行）
        """
        if not line:
            return None
            
        # 移除 "data: " 前缀
        if line.startswith("data:"):
            data_str = line[5:].strip()
        else:
            data_str = line.strip()
        
        # 检查结束标记
        if data_str == "[DONE]":
            return None
        
        # 尝试 JSON 解析
        try:
            return json.loads(data_str)
        except json.JSONDecodeError:
            # 如果不是 JSON，返回原始文本
            return {"type": "content", "value": data_str}
    
    @staticmethod
    def extract_content(payload: Dict[str, Any]) -> Optional[str]:
        """
        从解析后的 payload 中提取文本内容
        
        支持多种格式：
        1. OpenAI: choices[0].delta.content
        2. AnythingLLM: textResponse / textResponseChunk
        3. 直接字符串
        
        Args:
            payload: 解析后的数据字典
            
        Returns:
            提取的文本内容，或 None
        """
        if not payload or not isinstance(payload, dict):
            return None
        
        # 直接字符串
        if isinstance(payload.get("textResponse"), str):
            return payload["textResponse"]
        
        # AnythingLLM textResponseChunk
        if payload.get("type") == "textResponseChunk":
            chunk = payload.get("textResponse", "")
            if isinstance(chunk, str) and chunk:
                return chunk
        
        # OpenAI 格式
        choices = payload.get("choices", [])
        if choices and isinstance(choices, list) and len(choices) > 0:
            delta = choices[0].get("delta", {})
            content = delta.get("content")
            if content:
                return content
        
        # 其他可能的字段
        for key in ["content", "response", "token", "delta", "text"]:
            value = payload.get(key)
            if isinstance(value, str) and value:
                return value
        
        # 嵌套在 data 中
        data = payload.get("data")
        if isinstance(data, dict):
            return StreamParser.extract_content(data)
        
        return None
    
    @staticmethod
    def extract_status(payload: Dict[str, Any]) -> Optional[str]:
        """
        从 payload 中提取状态信息
        
        Args:
            payload: 解析后的数据字典
            
        Returns:
            状态文本，或 None
        """
        if not payload or not isinstance(payload, dict):
            return None
        
        event_type = payload.get("type")
        
        # AnythingLLM statusResponse
        if event_type == "statusResponse":
            text_resp = payload.get("textResponse", {})
            if isinstance(text_resp, dict):
                return text_resp.get("content")
            elif isinstance(text_resp, str):
                return text_resp
        
        # removeStatusResponse 等清除状态的事件
        if event_type in ("removeStatusResponse", "finalizeResponseStream", "abort"):
            return ""
        
        return None
    
    @classmethod
    def parse_chunk(cls, chunk: str) -> Dict[str, Any]:
        """
        解析完整的 SSE chunk
        
        Args:
            chunk: 原始的 SSE chunk 字符串
            
        Returns:
            结构化事件字典：
            - {type: "content", value: "..."}
            - {type: "status", value: "..."}
            - {type: "status_clear", value: ""}
            - {type: "error", value: "..."}
            - None (如果是结束标记)
        """
        if not chunk:
            return None
        
        # 处理多行 SSE（虽然通常一行一个事件）
        lines = chunk.split('\n')
        results = []
        
        for line in lines:
            parsed = cls.parse_sse_line(line)
            if parsed is None:
                continue
            
            # 检查是否是错误
            if isinstance(parsed, dict) and parsed.get("error"):
                results.append({
                    "type": "error",
                    "value": str(parsed["error"])
                })
                continue
            
            # 提取状态
            status = cls.extract_status(parsed)
            if status is not None:
                results.append({
                    "type": "status" if status else "status_clear",
                    "value": status
                })
                continue
            
            # 提取内容
            content = cls.extract_content(parsed)
            if content:
                results.append({
                    "type": "content",
                    "value": content
                })
        
        # 如果只有一个结果，直接返回；否则合并
        if len(results) == 1:
            return results[0]
        elif len(results) > 1:
            # 合并多个 content 事件
            content_values = [r["value"] for r in results if r["type"] == "content"]
            if content_values:
                return {
                    "type": "content",
                    "value": "".join(content_values)
                }
            return results[0]
        
        return None
    
    @staticmethod
    def sanitize_malformed_json(text: str) -> Optional[str]:
        """
        清理混合了 JSON 前缀的烂掉文本
        
        例如：'{"uuid":"...","type":"textResponseChunk"...}真正的文字内容'
        
        Args:
            text: 可能包含 JSON 垃圾的文本
            
        Returns:
            清理后的纯文本，或 None
        """
        if not text:
            return None
        
        # 尝试用正则移除 JSON 结构
        # 匹配最外层看似字典的结构并移除
        sanitized = re.sub(r'^\{.*?"type":"textResponseChunk".*?\}', '', text)
        
        if sanitized.strip():
            return sanitized.strip()
        
        return None
