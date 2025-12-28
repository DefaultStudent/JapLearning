"""
全局异常处理器
"""
from datetime import datetime
from typing import Union

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.utils.exceptions import APIException
from app.utils.logging_config import get_error_logger, get_logger

# 配置日志记录器
logger = get_logger("exceptions")
error_logger = get_error_logger()


async def api_exception_handler(request: Request, exc: APIException) -> JSONResponse:
    """处理自定义API异常"""
    error_logger.error(
        f"API异常: {exc.detail}",
        extra={
            "method": request.method,
            "path": request.url.path,
            "status_code": exc.status_code,
            "exception_type": "APIException",
            "client_ip": request.client.host if request.client else "unknown"
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "message": exc.detail,
            "timestamp": datetime.utcnow().isoformat(),
            "path": str(request.url.path)
        },
        headers=exc.headers
    )


async def http_exception_handler(request: Request, exc: Union[HTTPException, StarletteHTTPException]) -> JSONResponse:
    """处理HTTP异常"""
    error_logger.error(
        f"HTTP异常: {exc.detail}",
        extra={
            "method": request.method,
            "path": request.url.path,
            "status_code": exc.status_code,
            "exception_type": "HTTPException",
            "client_ip": request.client.host if request.client else "unknown"
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "message": exc.detail,
            "timestamp": datetime.utcnow().isoformat(),
            "path": str(request.url.path)
        }
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """处理请求验证异常"""
    error_logger.error(
        f"验证异常: 数据验证失败",
        extra={
            "method": request.method,
            "path": request.url.path,
            "validation_errors": exc.errors(),
            "exception_type": "RequestValidationError",
            "client_ip": request.client.host if request.client else "unknown"
        }
    )
    
    return JSONResponse(
        status_code=422,
        content={
            "error": True,
            "message": "数据验证失败",
            "timestamp": datetime.utcnow().isoformat(),
            "path": str(request.url.path),
            "details": exc.errors()
        }
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """处理通用异常"""
    error_logger.error(
        f"未处理异常: {str(exc)}",
        extra={
            "method": request.method,
            "path": request.url.path,
            "exception_type": type(exc).__name__,
            "client_ip": request.client.host if request.client else "unknown"
        },
        exc_info=True
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "message": "内部服务器错误",
            "timestamp": datetime.utcnow().isoformat(),
            "path": str(request.url.path)
        }
    )