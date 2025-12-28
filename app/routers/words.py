"""
单词API路由
实现单词相关的RESTful端点
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.services.word_service import WordService
from app.schemas.word import WordResponse, WordStudyResponse, ErrorResponse
from app.utils.logging_config import get_logger

# 获取路由日志记录器
logger = get_logger("words_router")

# 创建路由器
router = APIRouter(
    prefix="/words",
    tags=["words"],
    responses={
        404: {"model": ErrorResponse, "description": "资源未找到"},
        500: {"model": ErrorResponse, "description": "服务器内部错误"}
    }
)


@router.get(
    "/previous/{word_id}",
    response_model=WordResponse,
    summary="获取上一页单词",
    description="根据单词ID检索完整的单词信息（上一页功能）",
    responses={
        200: {"description": "成功返回单词信息"},
        404: {"description": "单词未找到"}
    }
)
async def get_previous_word(
    word_id: str,
    db: Session = Depends(get_db)
) -> WordResponse:
    """
    上一页：检索特定ID的单词
    
    Args:
        word_id: 单词ID
        db: 数据库会话（依赖注入）
        
    Returns:
        WordResponse: 完整的单词信息
        
    Raises:
        HTTPException: 当单词不存在时返回404错误
    """
    logger.info(f"请求获取单词: {word_id}")
    
    service = WordService(db)
    word = service.get_word_by_id(word_id)
    
    if not word:
        logger.warning(f"单词未找到: {word_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"单词ID '{word_id}' 未找到"
        )
    
    logger.info(f"成功返回单词: {word_id} - {word.word}")
    return WordResponse.model_validate(word)


@router.post(
    "/next/{word_id}",
    response_model=WordStudyResponse,
    summary="获取下一页单词",
    description="更新当前单词学习时间，然后返回下一个需要学习的单词（下一页功能）",
    responses={
        200: {"description": "成功返回下一个学习单词"},
        404: {"description": "当前单词未找到或没有更多需要学习的单词"}
    }
)
async def get_next_word(
    word_id: str,
    db: Session = Depends(get_db)
) -> WordStudyResponse:
    """
    下一页：更新当前单词学习时间，然后返回下一个需要学习的单词
    
    Args:
        word_id: 当前单词ID
        db: 数据库会话（依赖注入）
        
    Returns:
        WordStudyResponse: 下一个需要学习的单词信息
        
    Raises:
        HTTPException: 当当前单词不存在或没有更多需要学习的单词时返回404错误
    """
    logger.info(f"请求下一页单词，当前单词: {word_id}")
    
    service = WordService(db)
    
    # 1. 更新当前单词的学习时间
    current_word = service.update_study_time(word_id)
    if not current_word:
        logger.warning(f"当前单词未找到: {word_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"当前单词ID '{word_id}' 未找到"
        )
    
    # 2. 获取下一个需要学习的单词
    next_word = service.get_next_word_to_study()
    if not next_word:
        logger.info("没有更多需要学习的单词")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="没有更多需要学习的单词"
        )
    
    logger.info(f"成功返回下一个学习单词: {next_word.id} - {next_word.word}")
    return WordStudyResponse.model_validate(next_word)


@router.get(
    "/study/next",
    response_model=WordStudyResponse,
    summary="获取学习单词",
    description="获取一个需要学习的单词（不更新任何学习时间）",
    responses={
        200: {"description": "成功返回需要学习的单词"},
        404: {"description": "没有需要学习的单词"}
    }
)
async def get_word_to_study(
    db: Session = Depends(get_db)
) -> WordStudyResponse:
    """
    获取一个需要学习的单词（辅助端点）
    
    此端点不会更新任何单词的学习时间，仅用于查看下一个需要学习的单词
    
    Args:
        db: 数据库会话（依赖注入）
        
    Returns:
        WordStudyResponse: 需要学习的单词信息
        
    Raises:
        HTTPException: 当没有需要学习的单词时返回404错误
    """
    logger.info("请求获取学习单词")
    
    service = WordService(db)
    word = service.get_next_word_to_study()
    
    if not word:
        logger.info("没有需要学习的单词")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="没有需要学习的单词"
        )
    
    logger.info(f"成功返回学习单词: {word.id} - {word.word}")
    return WordStudyResponse.model_validate(word)