"""
数据库操作属性测试
测试数据库操作的往返一致性属性
"""
import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
import tempfile
import os
from contextlib import contextmanager

from app.database import Base
from app.models.word import Word


@contextmanager
def create_test_db():
    """创建测试用的内存SQLite数据库上下文管理器"""
    # 使用内存数据库避免文件清理问题
    engine = create_engine("sqlite:///:memory:", echo=False)
    
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    
    # 创建会话
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    try:
        yield TestingSessionLocal
    finally:
        # 清理会在内存数据库销毁时自动完成
        pass


# Hypothesis策略定义
word_id_strategy = st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')))
word_text_strategy = st.text(min_size=1, max_size=100, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs')))
attr_strategy = st.sampled_from(['n.', 'v.', 'adj.', 'adv.', 'prep.', 'conj.', 'pron.', 'interj.'])
detail_strategy = st.text(min_size=1, max_size=500, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs', 'Po')))
learned_time_strategy = st.integers(min_value=0, max_value=1000).map(str)


@settings(suppress_health_check=[HealthCheck.function_scoped_fixture], max_examples=100)
@given(
    word_id=word_id_strategy,
    word_text=word_text_strategy,
    attr=attr_strategy,
    detail=detail_strategy,
    learned_time=learned_time_strategy
)
def test_database_round_trip_consistency(word_id, word_text, attr, detail, learned_time):
    """
    **Feature: fastapi-restful-project, Property 6: 数据库操作往返一致性**
    **Validates: Requirements 4.1, 4.4**
    
    对于任意单词数据，通过数据库存储然后检索应当返回等价的数据对象（往返属性）
    """
    with create_test_db() as TestingSessionLocal:
        db = TestingSessionLocal()
        
        try:
            # 创建原始单词对象
            original_word = Word(
                id=word_id,
                word=word_text,
                attr=attr,
                detail=detail,
                learned_time=learned_time
            )
            
            # 存储到数据库
            db.add(original_word)
            db.commit()
            
            # 从数据库检索
            retrieved_word = db.query(Word).filter(Word.id == word_id).first()
            
            # 验证往返一致性
            assert retrieved_word is not None, "检索的单词不应为空"
            assert retrieved_word.id == original_word.id, "ID应该保持一致"
            assert retrieved_word.word == original_word.word, "单词文本应该保持一致"
            assert retrieved_word.attr == original_word.attr, "词性应该保持一致"
            assert retrieved_word.detail == original_word.detail, "详细说明应该保持一致"
            assert retrieved_word.learned_time == original_word.learned_time, "学习次数应该保持一致"
            
            # 验证时间戳字段被正确设置
            assert retrieved_word.insert_time is not None, "插入时间应该被设置"
            assert retrieved_word.update_time is not None, "更新时间应该被设置"
            assert retrieved_word.study_time is None, "学习时间初始应为空"
            
        finally:
            db.close()


@settings(suppress_health_check=[HealthCheck.function_scoped_fixture], max_examples=100)
@given(
    word_id=word_id_strategy,
    word_text=word_text_strategy,
    attr=attr_strategy,
    detail=detail_strategy,
    learned_time=learned_time_strategy
)
def test_database_update_round_trip_consistency(word_id, word_text, attr, detail, learned_time):
    """
    **Feature: fastapi-restful-project, Property 6: 数据库操作往返一致性 (更新操作)**
    **Validates: Requirements 4.1, 4.4**
    
    对于任意单词数据，更新操作后的往返一致性测试
    """
    with create_test_db() as TestingSessionLocal:
        db = TestingSessionLocal()
        
        try:
            # 创建并存储原始单词
            original_word = Word(
                id=word_id,
                word=word_text,
                attr=attr,
                detail=detail,
                learned_time="0"
            )
            
            db.add(original_word)
            db.commit()
            
            # 更新学习时间和次数
            study_time = datetime.utcnow()
            retrieved_word = db.query(Word).filter(Word.id == word_id).first()
            retrieved_word.study_time = study_time
            retrieved_word.learned_time = learned_time
            db.commit()
            
            # 再次检索验证更新
            updated_word = db.query(Word).filter(Word.id == word_id).first()
            
            # 验证更新后的往返一致性
            assert updated_word is not None, "更新后的单词不应为空"
            assert updated_word.id == word_id, "ID应该保持一致"
            assert updated_word.word == word_text, "单词文本应该保持一致"
            assert updated_word.attr == attr, "词性应该保持一致"
            assert updated_word.detail == detail, "详细说明应该保持一致"
            assert updated_word.learned_time == learned_time, "学习次数应该被正确更新"
            assert updated_word.study_time is not None, "学习时间应该被设置"
            
            # 验证时间戳的合理性
            time_diff = abs((updated_word.study_time - study_time).total_seconds())
            assert time_diff < 1.0, "学习时间应该接近设置的时间"
            
        finally:
            db.close()


@settings(suppress_health_check=[HealthCheck.function_scoped_fixture], max_examples=50)
@given(
    word_data_list=st.lists(
        st.tuples(
            word_id_strategy,
            word_text_strategy,
            attr_strategy,
            detail_strategy,
            learned_time_strategy
        ),
        min_size=1,
        max_size=10,
        unique_by=lambda x: x[0]  # 确保ID唯一
    )
)
def test_database_batch_round_trip_consistency(word_data_list):
    """
    **Feature: fastapi-restful-project, Property 6: 数据库操作往返一致性 (批量操作)**
    **Validates: Requirements 4.1, 4.4**
    
    对于任意批量单词数据，批量存储然后检索应当返回等价的数据对象集合
    """
    with create_test_db() as TestingSessionLocal:
        db = TestingSessionLocal()
        
        try:
            # 创建批量单词对象
            original_words = []
            for word_id, word_text, attr, detail, learned_time in word_data_list:
                word = Word(
                    id=word_id,
                    word=word_text,
                    attr=attr,
                    detail=detail,
                    learned_time=learned_time
                )
                original_words.append(word)
            
            # 批量存储到数据库
            db.add_all(original_words)
            db.commit()
            
            # 批量检索
            retrieved_words = db.query(Word).all()
            
            # 验证数量一致性
            assert len(retrieved_words) == len(original_words), "检索的单词数量应该与存储的一致"
            
            # 按ID排序以便比较
            original_words_dict = {word.id: word for word in original_words}
            retrieved_words_dict = {word.id: word for word in retrieved_words}
            
            # 验证每个单词的往返一致性
            for word_id in original_words_dict:
                original = original_words_dict[word_id]
                retrieved = retrieved_words_dict[word_id]
                
                assert retrieved.id == original.id, f"单词 {word_id} 的ID应该保持一致"
                assert retrieved.word == original.word, f"单词 {word_id} 的文本应该保持一致"
                assert retrieved.attr == original.attr, f"单词 {word_id} 的词性应该保持一致"
                assert retrieved.detail == original.detail, f"单词 {word_id} 的详细说明应该保持一致"
                assert retrieved.learned_time == original.learned_time, f"单词 {word_id} 的学习次数应该保持一致"
                
        finally:
            db.close()