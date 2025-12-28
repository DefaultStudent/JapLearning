"""
自定义异常类
"""
from typing import Any, Dict, Optional


class APIException(Exception):
    """API基础异常类"""
    
    def __init__(self, status_code: int, detail: str, headers: Optional[Dict[str, Any]] = None):
        self.status_code = status_code
        self.detail = detail
        self.headers = headers
        super().__init__(detail)


class NotFoundError(APIException):
    """资源未找到异常"""
    
    def __init__(self, detail: str = "资源未找到"):
        super().__init__(404, detail)


class ValidationError(APIException):
    """数据验证失败异常"""
    
    def __init__(self, detail: str = "数据验证失败"):
        super().__init__(400, detail)


class DatabaseError(APIException):
    """数据库操作异常"""
    
    def __init__(self, detail: str = "数据库操作失败"):
        super().__init__(500, detail)


class InternalServerError(APIException):
    """内部服务器错误异常"""
    
    def __init__(self, detail: str = "内部服务器错误"):
        super().__init__(500, detail)