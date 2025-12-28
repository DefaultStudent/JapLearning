"""
单词数据模型
定义单词表的SQLAlchemy模型
"""
from sqlalchemy import Column, String, DateTime, Integer
from sqlalchemy.sql import func
from app.database import Base
from datetime import datetime


class Word(Base):
    """单词模型类"""
    __tablename__ = "words"
    
    # 主键字段
    id = Column(String, primary_key=True, index=True)
    
    # 单词基本信息
    word = Column(String, nullable=False, index=True)
    attr = Column(String, nullable=False)  # 词性
    detail = Column(String, nullable=False)  # 详细说明
    
    # 时间戳字段
    insert_time = Column(DateTime, default=func.now(), nullable=False)
    update_time = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # 学习相关字段
    study_time = Column(DateTime, nullable=True)  # 学习时间，可为空
    learned_time = Column(String, default="0", nullable=False)  # 学习次数，存储为字符串
    
    def __repr__(self):
        return f"<Word(id='{self.id}', word='{self.word}', attr='{self.attr}')>"
    
    def __str__(self):
        return f"{self.word} ({self.attr}): {self.detail}"