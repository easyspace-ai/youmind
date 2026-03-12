"""AI Service 结构化异常类"""
from typing import Optional, Dict, Any


class AIError(Exception):
    """AI 服务基础异常类"""
    
    def __init__(
        self,
        message: str,
        error_code: str = "AI_ERROR",
        context: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.context = context or {}
        
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式，用于日志和 API 响应"""
        return {
            "error_code": self.error_code,
            "message": self.message,
            "context": self.context
        }


class AITimeoutError(AIError):
    """AI 响应超时异常"""
    
    def __init__(self, message: str = "AI 响应超时", context: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code="AI_TIMEOUT",
            context=context
        )


class AIConnectionError(AIError):
    """AI 服务连接异常"""
    
    def __init__(self, message: str = "AI 服务连接失败", context: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code="AI_CONNECTION_ERROR",
            context=context
        )


class AIAuthenticationError(AIError):
    """AI 服务认证异常"""
    
    def __init__(self, message: str = "AI 服务认证失败", context: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code="AI_AUTH_ERROR",
            context=context
        )


class AIStreamError(AIError):
    """AI 流式响应异常"""
    
    def __init__(self, message: str = "AI 流式响应错误", context: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code="AI_STREAM_ERROR",
            context=context
        )


class AIBillingError(AIError):
    """Token 计费异常"""
    
    def __init__(self, message: str = "Token 计费失败", context: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code="AI_BILLING_ERROR",
            context=context
        )
