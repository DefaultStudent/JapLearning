"""
单词相关的Pydantic模式
定义API请求和响应的数据结构
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class WordBase(BaseModel):
    """单词基础模式"""
    word: str = Field(..., description="单词")
    attr: str = Field(..., description="词性")
    detail: str = Field(..., description="详细说明")


class WordCreate(WordBase):
    """创建单词的请求模式"""
    id: str = Field(..., description="单词ID")


class WordUpdate(BaseModel):
    """更新单词的请求模式"""
    word: Optional[str] = Field(None, description="单词")
    attr: Optional[str] = Field(None, description="词性")
    detail: Optional[str] = Field(None, description="详细说明")


class WordResponse(WordBase):
    """单词完整响应模式（用于上一页功能）"""
    id: str = Field(..., description="单词ID")
    insert_time: datetime = Field(..., description="插入时间")
    update_time: datetime = Field(..., description="更新时间")
    study_time: Optional[datetime] = Field(None, description="学习时间")
    learned_time: str = Field(..., description="学习次数")
    
    class Config:
        from_attributes = True  # 支持从ORM模型创建


class WordStudyResponse(BaseModel):
    """单词学习响应模式（用于下一页功能）"""
    id: str = Field(..., description="单词ID")
    word: str = Field(..., description="单词")
    attr: str = Field(..., description="词性")
    detail: str = Field(..., description="详细说明")
    
    class Config:
        from_attributes = True  # 支持从ORM模型创建


class ErrorResponse(BaseModel):
    """错误响应模式"""
    error: bool = Field(True, description="是否为错误")
    message: str = Field(..., description="错误消息")
    timestamp: datetime = Field(..., description="时间戳")
    details: Optional[dict] = Field(None, description="错误详情")