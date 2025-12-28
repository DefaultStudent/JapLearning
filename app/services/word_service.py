"""
单词服务类
实现单词相关的业务逻辑操作
"""
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from app.models.word import Word
from app.utils.logging_config import get_logger
from datetime import datetime, timedelta
from typing import Optional


class WordService:
    """单词服务类，处理单词相关的业务逻辑"""
    
    def __init__(self, db: Session):
        """
        初始化单词服务
        
        Args:
            db: 数据库会话对象
        """
        self.db = db
        self.logger = get_logger("word_service")
    
    def get_word_by_id(self, word_id: str) -> Optional[Word]:
        """
        获取特定ID的单词（上一页功能）
        
        Args:
            word_id: 单词ID
            
        Returns:
            Word对象或None（如果未找到）
        """
        self.logger.debug(f"查询单词: {word_id}")
        
        word = self.db.query(Word).filter(Word.id == word_id).first()
        
        if word:
            self.logger.info(f"成功找到单词: {word_id} - {word.word}")
        else:
            self.logger.warning(f"未找到单词: {word_id}")
        
        return word
    
    def get_next_word_to_study(self) -> Optional[Word]:
        """
        获取下一个需要学习的单词
        
        智能选择逻辑：
        1. 优先选择从未学习过的单词（study_time为空）
        2. 其次选择距离上次学习时间超过一周的单词
        3. 在满足条件的单词中，按学习次数升序排列
        4. 学习次数相同时，按插入时间升序排列
        
        Returns:
            Word对象或None（如果没有需要学习的单词）
        """
        self.logger.debug("查询下一个需要学习的单词")
        
        # 计算一周前的时间
        one_week_ago = datetime.utcnow() - timedelta(weeks=1)
        
        # 查找学习时间为空或距离当前时间大于一周的单词
        # 按学习次数升序排列，优先返回学习次数少的
        word = self.db.query(Word).filter(
            or_(
                Word.study_time.is_(None),
                Word.study_time < one_week_ago
            )
        ).order_by(
            Word.learned_time.asc(),
            Word.insert_time.asc()
        ).first()
        
        if word:
            self.logger.info(f"选择学习单词: {word.id} - {word.word} (学习次数: {word.learned_time})")
        else:
            self.logger.info("没有找到需要学习的单词")
        
        return word
    
    def update_study_time(self, word_id: str) -> Optional[Word]:
        """
        更新单词的学习时间为当前时间，并增加学习次数
        
        Args:
            word_id: 要更新的单词ID
            
        Returns:
            更新后的Word对象或None（如果单词不存在）
        """
        self.logger.debug(f"更新单词学习时间: {word_id}")
        
        word = self.get_word_by_id(word_id)
        if word:
            # 记录更新前的状态
            old_count = word.learned_time
            old_study_time = word.study_time
            
            # 更新学习时间为当前时间
            word.study_time = datetime.utcnow()
            
            # 增加学习次数
            current_count = int(word.learned_time) if word.learned_time.isdigit() else 0
            word.learned_time = str(current_count + 1)
            
            # 提交更改
            self.db.commit()
            self.db.refresh(word)
            
            self.logger.info(
                f"成功更新单词学习记录: {word_id} - {word.word}, "
                f"学习次数: {old_count} -> {word.learned_time}, "
                f"学习时间: {old_study_time} -> {word.study_time}"
            )
        else:
            self.logger.error(f"尝试更新不存在的单词: {word_id}")
        
        return word