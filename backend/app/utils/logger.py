"""结构化日志工具"""
import logging
import sys
from typing import Optional, Dict, Any
from datetime import datetime


def get_logger(
    name: str,
    level: int = logging.INFO,
    format_type: str = "structured"
) -> logging.Logger:
    """
    获取配置好的 logger
    
    Args:
        name: logger 名称（通常是 __name__）
        level: 日志级别
        format_type: 格式类型 ("structured" | "simple")
        
    Returns:
        配置好的 Logger 实例
    """
    logger = logging.getLogger(name)
    
    # 如果已经有 handler，不再添加
    if logger.handlers:
        return logger
    
    logger.setLevel(level)
    
    # 控制台 handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    
    # 设置格式
    if format_type == "structured":
        formatter = StructuredFormatter()
    else:
        formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 不传播到根 logger
    logger.propagate = False
    
    return logger


class StructuredFormatter(logging.Formatter):
    """
    结构化日志格式器
    
    输出格式：
    [TIMESTAMP] [LEVEL] [MODULE] message {context}
    """
    
    def format(self, record: logging.LogRecord) -> str:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        level = record.levelname
        module = record.name.split('.')[-1]
        message = record.getMessage()
        
        # 构建基础格式
        log_parts = [
            f"[{timestamp}]",
            f"[{level}]",
            f"[{module}]",
            message
        ]
        
        # 如果有额外上下文，添加到日志中
        context = getattr(record, 'context', None)
        if context and isinstance(context, dict):
            context_str = ' '.join(f'{k}={v}' for k, v in context.items())
            log_parts.append(f"{{{context_str}}}")
        
        return ' '.join(log_parts)


# 便捷函数
def log_debug(logger: logging.Logger, message: str, context: Optional[Dict[str, Any]] = None):
    """记录 DEBUG 级别日志"""
    extra = {'context': context} if context else {}
    logger.debug(message, extra=extra)


def log_info(logger: logging.Logger, message: str, context: Optional[Dict[str, Any]] = None):
    """记录 INFO 级别日志"""
    extra = {'context': context} if context else {}
    logger.info(message, extra=extra)


def log_warning(logger: logging.Logger, message: str, context: Optional[Dict[str, Any]] = None):
    """记录 WARNING 级别日志"""
    extra = {'context': context} if context else {}
    logger.warning(message, extra=extra)


def log_error(logger: logging.Logger, message: str, exc_info: bool = False, context: Optional[Dict[str, Any]] = None):
    """记录 ERROR 级别日志"""
    extra = {'context': context} if context else {}
    logger.error(message, exc_info=exc_info, extra=extra)


def log_exception(logger: logging.Logger, message: str, context: Optional[Dict[str, Any]] = None):
    """记录异常堆栈"""
    extra = {'context': context} if context else {}
    logger.exception(message, extra=extra)
