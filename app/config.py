"""
配置管理模块
使用Pydantic BaseSettings从环境变量加载配置
支持多环境配置（开发、测试、生产）
"""
from pydantic_settings import BaseSettings
from pydantic import Field, validator
from typing import Optional, Literal
from enum import Enum
import os


class Environment(str, Enum):
    """环境枚举"""
    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """应用配置类"""
    
    # 环境设置 - 必须首先定义，因为其他配置可能依赖它
    environment: Environment = Field(
        default=Environment.DEVELOPMENT,
        description="应用运行环境"
    )
    
    # 数据库配置
    postgres_server: str = Field(
        default="localhost",
        description="PostgreSQL服务器地址"
    )
    postgres_port: int = Field(
        default=5432,
        ge=1,
        le=65535,
        description="PostgreSQL端口号"
    )
    postgres_db: str = Field(
        default="postgres",
        min_length=1,
        description="数据库名称"
    )
    postgres_user: str = Field(
        default="postgres",
        min_length=1,
        description="数据库用户名"
    )
    postgres_password: str = Field(
        default="yourpassword",
        min_length=1,
        description="数据库密码"
    )
    
    # 应用配置
    debug: bool = Field(
        default=False,
        description="调试模式开关"
    )
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        description="日志级别"
    )
    
    # 服务器配置
    host: str = Field(
        default="0.0.0.0",
        description="服务器绑定地址"
    )
    port: int = Field(
        default=8000,
        ge=1,
        le=65535,
        description="服务器端口号"
    )
    
    # API配置
    api_v1_prefix: str = Field(
        default="/api/v1",
        description="API v1路径前缀"
    )
    project_name: str = Field(
        default="单词学习API",
        description="项目名称"
    )
    version: str = Field(
        default="1.0.0",
        description="API版本"
    )
    
    # 安全配置
    secret_key: Optional[str] = Field(
        default=None,
        description="应用密钥（生产环境必需）"
    )
    
    @validator("debug")
    def validate_debug_mode(cls, v, values):
        """验证调试模式设置"""
        environment = values.get("environment")
        if environment == Environment.PRODUCTION and v:
            raise ValueError("生产环境不能启用调试模式")
        return v
    
    @validator("secret_key")
    def validate_secret_key(cls, v, values):
        """验证密钥设置"""
        environment = values.get("environment")
        if environment == Environment.PRODUCTION and not v:
            raise ValueError("生产环境必须设置SECRET_KEY")
        return v
    
    @validator("log_level")
    def validate_log_level(cls, v, values):
        """根据环境调整日志级别"""
        environment = values.get("environment")
        if environment == Environment.PRODUCTION and v == "DEBUG":
            raise ValueError("生产环境不建议使用DEBUG日志级别")
        return v
    
    @property
    def database_url(self) -> str:
        """构建数据库连接URL"""
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_server}:{self.postgres_port}/{self.postgres_db}"
    
    @property
    def is_development(self) -> bool:
        """是否为开发环境"""
        return self.environment == Environment.DEVELOPMENT
    
    @property
    def is_testing(self) -> bool:
        """是否为测试环境"""
        return self.environment == Environment.TESTING
    
    @property
    def is_production(self) -> bool:
        """是否为生产环境"""
        return self.environment == Environment.PRODUCTION
    
    def get_env_file(self) -> str:
        """根据环境获取对应的配置文件"""
        env_files = {
            Environment.DEVELOPMENT: ".env",
            Environment.TESTING: ".env.testing",
            Environment.PRODUCTION: ".env.production"
        }
        return env_files.get(self.environment, ".env")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        # 允许从多个环境文件加载
        env_nested_delimiter = "__"


def get_settings() -> Settings:
    """获取配置实例的工厂函数"""
    # 首先从环境变量获取环境类型
    env = os.getenv("ENVIRONMENT", "development").lower()
    
    # 根据环境类型加载对应的配置文件
    env_files = {
        "development": ".env",
        "testing": ".env.testing", 
        "production": ".env.production"
    }
    
    env_file = env_files.get(env, ".env")
    
    # 创建配置实例
    try:
        settings = Settings(_env_file=env_file)
        return settings
    except Exception as e:
        # 如果配置加载失败，提供清晰的错误信息
        raise ValueError(f"配置加载失败: {str(e)}. 请检查环境变量和配置文件 {env_file}")


# 全局配置实例
settings = get_settings()