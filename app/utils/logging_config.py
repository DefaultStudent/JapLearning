"""
日志配置模块
提供统一的日志配置和格式化
"""
import logging
import logging.config
import sys
from datetime import datetime
from typing import Dict, Any
from pathlib import Path

from app.config import settings


class RequestResponseFormatter(logging.Formatter):
    """自定义格式化器，用于请求/响应日志"""
    
    def format(self, record: logging.LogRecord) -> str:
        # 添加时间戳
        record.timestamp = datetime.utcnow().isoformat()
        
        # 基础格式
        base_format = "%(timestamp)s - %(name)s - %(levelname)s - %(message)s"
        
        # 如果有额外的请求信息，添加到日志中
        if hasattr(record, 'method'):
            base_format = "%(timestamp)s - %(name)s - %(levelname)s - [%(method)s %(path)s] - %(message)s"
        
        formatter = logging.Formatter(base_format)
        return formatter.format(record)


class ErrorFormatter(logging.Formatter):
    """错误日志专用格式化器"""
    
    def format(self, record: logging.LogRecord) -> str:
        # 添加时间戳
        record.timestamp = datetime.utcnow().isoformat()
        
        # 错误日志格式
        error_format = "%(timestamp)s - %(name)s - %(levelname)s - %(message)s"
        
        # 如果有异常信息，添加堆栈跟踪
        if record.exc_info:
            error_format += "\nException: %(exc_text)s"
        
        formatter = logging.Formatter(error_format)
        return formatter.format(record)


def setup_logging() -> None:
    """
    设置应用程序的日志配置
    根据环境和配置设置不同的日志级别和输出
    """
    
    # 确保日志目录存在
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # 日志配置字典
    logging_config: Dict[str, Any] = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "()": RequestResponseFormatter,
            },
            "error": {
                "()": ErrorFormatter,
            },
            "simple": {
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S",
            }
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "level": settings.log_level.upper(),
                "formatter": "default",
                "stream": sys.stdout,
            },
            "file": {
                "class": "logging.handlers.RotatingFileHandler",
                "level": "INFO",
                "formatter": "default",
                "filename": "logs/app.log",
                "maxBytes": 10485760,  # 10MB
                "backupCount": 5,
                "encoding": "utf-8",
            },
            "error_file": {
                "class": "logging.handlers.RotatingFileHandler",
                "level": "ERROR",
                "formatter": "error",
                "filename": "logs/error.log",
                "maxBytes": 10485760,  # 10MB
                "backupCount": 5,
                "encoding": "utf-8",
            },
            "access_file": {
                "class": "logging.handlers.RotatingFileHandler",
                "level": "INFO",
                "formatter": "simple",
                "filename": "logs/access.log",
                "maxBytes": 10485760,  # 10MB
                "backupCount": 5,
                "encoding": "utf-8",
            }
        },
        "loggers": {
            "": {  # root logger
                "level": settings.log_level.upper(),
                "handlers": ["console", "file"],
                "propagate": False,
            },
            "app": {
                "level": settings.log_level.upper(),
                "handlers": ["console", "file"],
                "propagate": False,
            },
            "app.error": {
                "level": "ERROR",
                "handlers": ["console", "error_file"],
                "propagate": False,
            },
            "app.access": {
                "level": "INFO",
                "handlers": ["access_file"],
                "propagate": False,
            },
            "uvicorn": {
                "level": "INFO",
                "handlers": ["console", "file"],
                "propagate": False,
            },
            "uvicorn.access": {
                "level": "INFO",
                "handlers": ["access_file"],
                "propagate": False,
            },
            "sqlalchemy.engine": {
                "level": "WARNING" if settings.environment == "production" else "INFO",
                "handlers": ["console", "file"],
                "propagate": False,
            }
        }
    }
    
    # 在开发环境中，降低某些日志级别以减少噪音
    if settings.environment == "development":
        logging_config["loggers"]["uvicorn"]["level"] = "WARNING"
        logging_config["loggers"]["uvicorn.access"]["level"] = "WARNING"
    
    # 应用日志配置
    logging.config.dictConfig(logging_config)
    
    # 获取应用日志记录器并记录启动信息
    logger = logging.getLogger("app")
    logger.info(f"日志系统已初始化 - 环境: {settings.environment}, 级别: {settings.log_level}")


def get_logger(name: str) -> logging.Logger:
    """
    获取指定名称的日志记录器
    
    Args:
        name: 日志记录器名称
        
    Returns:
        配置好的日志记录器实例
    """
    return logging.getLogger(f"app.{name}")


def get_access_logger() -> logging.Logger:
    """获取访问日志记录器"""
    return logging.getLogger("app.access")


def get_error_logger() -> logging.Logger:
    """获取错误日志记录器"""
    return logging.getLogger("app.error")