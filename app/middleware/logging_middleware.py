"""
日志记录中间件
用于记录HTTP请求和响应信息
"""
import time
import json
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.utils.logging_config import get_access_logger, get_error_logger


class LoggingMiddleware(BaseHTTPMiddleware):
    """
    HTTP请求/响应日志记录中间件
    记录所有进入的请求和对应的响应信息
    """
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        self.access_logger = get_access_logger()
        self.error_logger = get_error_logger()
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        处理HTTP请求并记录日志
        
        Args:
            request: FastAPI请求对象
            call_next: 下一个中间件或路由处理器
            
        Returns:
            HTTP响应对象
        """
        # 记录请求开始时间
        start_time = time.time()
        
        # 获取请求信息
        method = request.method
        url = str(request.url)
        path = request.url.path
        query_params = str(request.query_params) if request.query_params else ""
        client_ip = self._get_client_ip(request)
        user_agent = request.headers.get("user-agent", "")
        
        # 记录请求日志
        request_log = {
            "type": "request",
            "method": method,
            "path": path,
            "url": url,
            "query_params": query_params,
            "client_ip": client_ip,
            "user_agent": user_agent,
            "timestamp": time.time()
        }
        
        self.access_logger.info(
            f"请求开始: {method} {path}",
            extra={
                "method": method,
                "path": path,
                "client_ip": client_ip,
                "request_data": request_log
            }
        )
        
        # 处理请求
        try:
            response = await call_next(request)
            
            # 计算处理时间
            process_time = time.time() - start_time
            
            # 记录响应日志
            response_log = {
                "type": "response",
                "status_code": response.status_code,
                "process_time": round(process_time, 4),
                "response_size": len(response.body) if hasattr(response, 'body') else 0
            }
            
            # 根据状态码选择日志级别
            if response.status_code >= 500:
                self.error_logger.error(
                    f"请求完成: {method} {path} - {response.status_code} - {process_time:.4f}s",
                    extra={
                        "method": method,
                        "path": path,
                        "status_code": response.status_code,
                        "process_time": process_time,
                        "response_data": response_log
                    }
                )
            elif response.status_code >= 400:
                self.access_logger.warning(
                    f"请求完成: {method} {path} - {response.status_code} - {process_time:.4f}s",
                    extra={
                        "method": method,
                        "path": path,
                        "status_code": response.status_code,
                        "process_time": process_time,
                        "response_data": response_log
                    }
                )
            else:
                self.access_logger.info(
                    f"请求完成: {method} {path} - {response.status_code} - {process_time:.4f}s",
                    extra={
                        "method": method,
                        "path": path,
                        "status_code": response.status_code,
                        "process_time": process_time,
                        "response_data": response_log
                    }
                )
            
            # 添加响应头
            response.headers["X-Process-Time"] = str(process_time)
            
            return response
            
        except Exception as exc:
            # 计算处理时间
            process_time = time.time() - start_time
            
            # 记录异常日志
            self.error_logger.error(
                f"请求异常: {method} {path} - {process_time:.4f}s",
                extra={
                    "method": method,
                    "path": path,
                    "process_time": process_time,
                    "exception": str(exc),
                    "exception_type": type(exc).__name__
                },
                exc_info=True
            )
            
            # 重新抛出异常，让全局异常处理器处理
            raise exc
    
    def _get_client_ip(self, request: Request) -> str:
        """
        获取客户端IP地址
        考虑代理和负载均衡器的情况
        
        Args:
            request: FastAPI请求对象
            
        Returns:
            客户端IP地址字符串
        """
        # 检查常见的代理头
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            # X-Forwarded-For 可能包含多个IP，取第一个
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # 如果没有代理头，使用客户端地址
        if request.client:
            return request.client.host
        
        return "unknown"


class RequestResponseLoggingMiddleware(BaseHTTPMiddleware):
    """
    详细的请求/响应内容日志记录中间件
    仅在调试模式下启用，记录请求和响应的详细内容
    """
    
    def __init__(self, app: ASGIApp, enabled: bool = False):
        super().__init__(app)
        self.enabled = enabled
        self.logger = get_access_logger()
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """处理请求并记录详细内容"""
        if not self.enabled:
            return await call_next(request)
        
        # 记录请求体（仅对POST/PUT/PATCH请求）
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                body = await request.body()
                if body:
                    # 尝试解析JSON
                    try:
                        body_json = json.loads(body.decode())
                        self.logger.debug(
                            f"请求体: {request.method} {request.url.path}",
                            extra={"request_body": body_json}
                        )
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        self.logger.debug(
                            f"请求体 (非JSON): {request.method} {request.url.path}",
                            extra={"request_body_size": len(body)}
                        )
                
                # 重新构造请求对象，因为body已经被读取
                async def receive():
                    return {"type": "http.request", "body": body}
                
                request._receive = receive
                
            except Exception as e:
                self.logger.warning(f"无法读取请求体: {e}")
        
        # 处理请求
        response = await call_next(request)
        
        # 记录响应内容（仅在调试级别）
        if hasattr(response, 'body') and response.body:
            try:
                # 尝试解析响应体
                response_body = response.body.decode()
                if len(response_body) < 1000:  # 只记录小于1KB的响应
                    try:
                        response_json = json.loads(response_body)
                        self.logger.debug(
                            f"响应体: {request.method} {request.url.path}",
                            extra={"response_body": response_json}
                        )
                    except json.JSONDecodeError:
                        self.logger.debug(
                            f"响应体 (非JSON): {request.method} {request.url.path}",
                            extra={"response_body": response_body[:200]}
                        )
                else:
                    self.logger.debug(
                        f"响应体过大: {request.method} {request.url.path}",
                        extra={"response_body_size": len(response_body)}
                    )
            except Exception as e:
                self.logger.warning(f"无法读取响应体: {e}")
        
        return response