"""
FastAPI应用主入口
"""
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from datetime import datetime

from app.config import settings
from app.routers import words_router
from app.utils import (
    APIException,
    api_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    general_exception_handler
)
from app.utils.logging_config import setup_logging, get_logger
from app.middleware import LoggingMiddleware, RequestResponseLoggingMiddleware

# 初始化日志系统
setup_logging()

# 获取应用日志记录器
logger = get_logger("main")

# 创建FastAPI应用实例
app = FastAPI(
    title=settings.project_name,
    description="一个用于单词学习的RESTful API",
    version=settings.version,
    debug=settings.debug
)

# 记录应用启动
logger.info(f"正在启动{settings.project_name} - 环境: {settings.environment.value}, 调试模式: {settings.debug}")

# 添加日志记录中间件
app.add_middleware(LoggingMiddleware)

# 在调试模式下添加详细的请求/响应日志记录
if settings.debug:
    app.add_middleware(RequestResponseLoggingMiddleware, enabled=True)
    logger.info("已启用详细请求/响应日志记录（调试模式）")

# 配置CORS中间件
cors_origins = ["*"] if settings.is_development else []  # 生产环境应限制具体域名
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger.info(f"已配置CORS中间件 - 允许的源: {cors_origins}")

# 注册全局异常处理器
app.add_exception_handler(APIException, api_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

logger.info("已注册全局异常处理器")

# 注册路由
app.include_router(words_router, prefix=settings.api_v1_prefix)

logger.info(f"已注册API路由 - 前缀: {settings.api_v1_prefix}")


@app.get("/")
async def root():
    """根端点"""
    logger.info("访问根端点")
    return {
        "message": f"欢迎使用{settings.project_name}",
        "version": settings.version,
        "environment": settings.environment.value
    }


@app.get("/health")
async def health_check():
    """健康检查端点"""
    logger.debug("健康检查请求")
    return {
        "status": "healthy",
        "environment": settings.environment.value,
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.version
    }