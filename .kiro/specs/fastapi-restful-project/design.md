# 设计文档

## 概述

本设计文档描述了一个简单而高效的Python FastAPI项目的架构和实现方案。该项目遵循RESTful API设计原则，使用PostgreSQL作为数据库，支持Docker容器化部署。项目结构简洁明了，专注于核心功能，易于理解和维护。

## 架构

### 整体架构

```mermaid
graph TB
    Client[客户端] --> FastAPI[FastAPI应用]
    FastAPI --> Router[路由层]
    Router --> Service[服务层]
    Service --> Model[数据模型层]
    Model --> PostgreSQL[(PostgreSQL数据库)]
    
    FastAPI --> Middleware[中间件]
    Middleware --> Logger[日志系统]
    
    Config[配置管理] --> FastAPI
    Docker[Docker容器] --> FastAPI
```

### 分层架构

1. **API层** - FastAPI路由和端点定义
2. **服务层** - 业务逻辑处理
3. **数据访问层** - SQLAlchemy模型和数据库操作
4. **配置层** - 环境变量和配置管理

## 组件和接口

### 项目目录结构

```
fastapi-project/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI应用入口
│   ├── config.py            # 配置管理
│   ├── database.py          # 数据库连接
│   ├── models/              # SQLAlchemy模型
│   │   ├── __init__.py
│   │   └── word.py          # 单词模型
│   ├── schemas/             # Pydantic模式
│   │   ├── __init__.py
│   │   └── word.py          # 单词模式
│   ├── routers/             # API路由
│   │   ├── __init__.py
│   │   └── words.py         # 单词路由
│   ├── services/            # 业务逻辑
│   │   ├── __init__.py
│   │   └── word_service.py  # 单词服务
│   └── utils/               # 工具函数
│       ├── __init__.py
│       └── exceptions.py    # 自定义异常
├── tests/                   # 测试文件
│   ├── __init__.py
│   └── test_words.py
├── alembic/                 # 数据库迁移
├── requirements.txt         # Python依赖
├── Dockerfile              # Docker镜像构建
├── docker-compose.yml      # Docker编排
├── .env.example            # 环境变量示例
├── alembic.ini             # Alembic配置
└── README.md               # 项目说明
```

### 核心组件接口

#### 1. FastAPI应用 (main.py)
```python
from fastapi import FastAPI
from app.routers import words
from app.database import engine
from app.models import Base

app = FastAPI(title="单词学习API")
app.include_router(words.router, prefix="/api/v1")

# 全局异常处理器
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    # 处理全局异常
    pass
```

#### 2. 数据库连接 (database.py)
```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# PostgreSQL连接
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 数据库依赖注入
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

#### 3. 配置管理 (config.py)
```python
from pydantic import BaseSettings

class Settings(BaseSettings):
    database_url: str
    debug: bool = False
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"

settings = Settings()
```

#### 4. 数据模型 (models/word.py)
```python
from sqlalchemy import Column, String, DateTime, Integer
from app.database import Base
from datetime import datetime

class Word(Base):
    __tablename__ = "words"
    
    id = Column(String, primary_key=True, index=True)
    word = Column(String, nullable=False, index=True)
    attr = Column(String, nullable=False)  # 词性
    detail = Column(String, nullable=False)  # 详细说明
    insert_time = Column(DateTime, default=datetime.utcnow)
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    study_time = Column(DateTime, nullable=True)  # 学习时间，可为空
    learned_time = Column(String, default="0")  # 学习次数，存储为字符串
```

#### 5. Pydantic模式 (schemas/word.py)
```python
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class WordBase(BaseModel):
    word: str
    attr: str
    detail: str

class WordCreate(WordBase):
    id: str

class WordUpdate(BaseModel):
    word: Optional[str] = None
    attr: Optional[str] = None
    detail: Optional[str] = None

class WordResponse(WordBase):
    id: str
    insert_time: datetime
    update_time: datetime
    study_time: Optional[datetime]
    learned_time: str
    
    class Config:
        orm_mode = True

class WordStudyResponse(BaseModel):
    id: str
    word: str
    attr: str
    detail: str
    
    class Config:
        orm_mode = True
```

#### 6. 服务层 (services/word_service.py)
```python
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from app.models.word import Word
from app.schemas.word import WordCreate, WordUpdate
from datetime import datetime, timedelta
from typing import Optional

class WordService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_word_by_id(self, word_id: str) -> Optional[Word]:
        """获取特定ID的单词（上一页功能）"""
        return self.db.query(Word).filter(Word.id == word_id).first()
    
    def get_next_word_to_study(self) -> Optional[Word]:
        """获取下一个需要学习的单词"""
        one_week_ago = datetime.utcnow() - timedelta(weeks=1)
        
        # 查找学习时间为空或距离当前时间大于一周的单词
        # 按学习次数升序排列，优先返回学习次数少的
        return self.db.query(Word).filter(
            or_(
                Word.study_time.is_(None),
                Word.study_time < one_week_ago
            )
        ).order_by(
            Word.learned_time.asc(),
            Word.insert_time.asc()
        ).first()
    
    def update_study_time(self, word_id: str) -> Optional[Word]:
        """更新单词的学习时间为当前时间，并增加学习次数"""
        word = self.get_word_by_id(word_id)
        if word:
            word.study_time = datetime.utcnow()
            # 增加学习次数
            current_count = int(word.learned_time) if word.learned_time.isdigit() else 0
            word.learned_time = str(current_count + 1)
            self.db.commit()
            self.db.refresh(word)
        return word
```

#### 7. API路由 (routers/words.py)
```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.word_service import WordService
from app.schemas.word import WordResponse, WordStudyResponse

router = APIRouter(prefix="/words", tags=["words"])

@router.get("/previous/{word_id}", response_model=WordResponse)
async def get_previous_word(word_id: str, db: Session = Depends(get_db)):
    """上一页：检索特定ID的单词"""
    service = WordService(db)
    word = service.get_word_by_id(word_id)
    if not word:
        raise HTTPException(status_code=404, detail="单词未找到")
    return word

@router.post("/next/{word_id}", response_model=WordStudyResponse)
async def get_next_word(word_id: str, db: Session = Depends(get_db)):
    """下一页：更新当前单词学习时间，然后返回下一个需要学习的单词"""
    service = WordService(db)
    
    # 1. 更新当前单词的学习时间
    current_word = service.update_study_time(word_id)
    if not current_word:
        raise HTTPException(status_code=404, detail="当前单词未找到")
    
    # 2. 获取下一个需要学习的单词
    next_word = service.get_next_word_to_study()
    if not next_word:
        raise HTTPException(status_code=404, detail="没有更多需要学习的单词")
    
    return WordStudyResponse(
        id=next_word.id,
        word=next_word.word,
        attr=next_word.attr,
        detail=next_word.detail
    )

@router.get("/study/next", response_model=WordStudyResponse)
async def get_word_to_study(db: Session = Depends(get_db)):
    """获取一个需要学习的单词（不更新任何学习时间）"""
    service = WordService(db)
    word = service.get_next_word_to_study()
    if not word:
        raise HTTPException(status_code=404, detail="没有需要学习的单词")
    
    return WordStudyResponse(
        id=word.id,
        word=word.word,
        attr=word.attr,
        detail=word.detail
    )
```

## 数据模型

### 数据库设计

### 数据库设计

#### 单词表 (words)
```sql
CREATE TABLE words (
    id VARCHAR PRIMARY KEY,
    word VARCHAR NOT NULL,
    attr VARCHAR NOT NULL,  -- 词性
    detail VARCHAR NOT NULL,  -- 详细说明
    insert_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    study_time TIMESTAMP NULL,  -- 学习时间，可为空
    learned_time VARCHAR DEFAULT '0'  -- 学习次数，存储为字符串
);

-- 创建索引以优化查询性能
CREATE INDEX idx_words_study_time ON words(study_time);
CREATE INDEX idx_words_learned_time ON words(learned_time);
CREATE INDEX idx_words_word ON words(word);
```

### 数据流

### 数据流

1. **上一页请求流程**:
   - 客户端发送GET请求到 `/words/previous/{word_id}`
   - FastAPI路由接收请求
   - 服务层根据ID查询单词
   - 返回完整的单词信息

2. **下一页请求流程**:
   - 客户端发送POST请求到 `/words/next/{word_id}`
   - 更新当前单词的学习时间为系统当前时间
   - 增加当前单词的学习次数
   - 查询下一个需要学习的单词（学习时间为空或大于一周）
   - 按学习次数升序排列，返回学习次数最少的单词
   - 返回单词的基本信息（id、word、attr、detail）

3. **错误处理流程**:
   - 捕获异常
   - 记录错误日志
   - 返回标准化错误响应

## 错误处理

### 异常类型

```python
class APIException(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail

class NotFoundError(APIException):
    def __init__(self, detail: str = "资源未找到"):
        super().__init__(404, detail)

class ValidationError(APIException):
    def __init__(self, detail: str = "数据验证失败"):
        super().__init__(400, detail)
```

### 全局异常处理器

```python
@app.exception_handler(APIException)
async def api_exception_handler(request: Request, exc: APIException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "message": exc.detail,
            "timestamp": datetime.utcnow().isoformat()
        }
    )
```

### 标准错误响应格式

```json
{
    "error": true,
    "message": "错误描述",
    "timestamp": "2023-12-28T10:30:00Z",
    "details": {}
}
```

## 测试策略

### 测试方法

本项目采用双重测试方法：

1. **单元测试** - 验证特定示例、边界情况和错误条件
2. **属性测试** - 验证通用属性在所有输入中都成立

两种测试方法互补，共同确保全面覆盖：
- 单元测试捕获具体错误
- 属性测试验证通用正确性

### 测试配置

- 使用pytest作为测试框架
- 使用pytest-asyncio支持异步测试
- 每个属性测试最少运行100次迭代
- 测试数据库使用SQLite内存数据库

### 测试标签格式

每个属性测试必须包含注释，引用设计文档属性：
**Feature: fastapi-restful-project, Property {number}: {property_text}**
## 正确性属性

*属性是应该在系统的所有有效执行中保持为真的特征或行为——本质上是关于系统应该做什么的正式声明。属性作为人类可读规范和机器可验证正确性保证之间的桥梁。*

基于单词学习API的需求分析，以下属性必须在所有有效输入和系统状态下保持为真：

### 属性 1: 单词检索准确性
*对于任意* 存在的单词ID，通过上一页API应当能够准确检索到对应的完整单词信息
**验证需求: 需求 2.1**

### 属性 2: 学习时间更新一致性
*对于任意* 有效的单词ID，调用下一页API应当将该单词的学习时间更新为当前系统时间，并增加学习次数
**验证需求: 需求 2.2**

### 属性 3: 学习单词选择逻辑
*对于任意* 数据库状态，下一页API返回的单词应当满足：学习时间为空或距离当前时间大于一周，且优先选择学习次数较少的单词
**验证需求: 需求 2.2**

### 属性 4: 数据验证双向性
*对于任意* 请求数据，有效数据应当通过Pydantic验证并被正确处理，无效数据应当被拒绝并返回详细错误信息
**验证需求: 需求 3.1, 3.2**

### 属性 5: 响应序列化一致性
*对于任意* API响应，所有数据都应当使用Pydantic模型进行序列化，确保响应格式的一致性
**验证需求: 需求 3.3**

### 属性 6: 数据库操作往返一致性
*对于任意* 单词数据，通过数据库存储然后检索应当返回等价的数据对象（往返属性）
**验证需求: 需求 4.1, 4.4**

### 属性 7: 统一错误处理
*对于任意* 系统异常，应当被全局异常处理器捕获并返回统一格式的错误响应
**验证需求: 需求 5.1, 5.3**

### 属性 8: 日志记录完整性
*对于任意* 请求和错误事件，系统应当记录包含时间戳的详细日志信息
**验证需求: 需求 5.2, 5.4**

### 属性 9: 配置加载灵活性
*对于任意* 有效的环境变量配置，系统应当正确加载并应用配置，支持多环境部署
**验证需求: 需求 6.1, 6.2**

### 属性 10: 配置验证严格性
*对于任意* 无效或缺失的关键配置，系统应当拒绝启动并提供清晰的错误信息
**验证需求: 需求 6.3**
## Docker部署配置

### Dockerfile设计

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY app/ ./app/
COPY alembic/ ./alembic/
COPY alembic.ini .

# 创建非root用户
RUN useradd --create-home --shell /bin/bash app
USER app

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose配置

```yaml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/fastapi_db
      - DEBUG=true
    depends_on:
      - db
    volumes:
      - ./app:/app/app
    
  db:
    image: postgres:15
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=fastapi_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

## 部署策略

### 环境配置

1. **开发环境**
   - 使用docker-compose进行本地开发
   - 启用调试模式和详细日志
   - 使用本地PostgreSQL容器

2. **测试环境**
   - 使用内存SQLite数据库进行快速测试
   - 启用测试特定的配置

3. **生产环境**
   - 使用外部PostgreSQL数据库
   - 禁用调试模式
   - 配置生产级日志记录

### 健康检查

```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }
```

## 性能考虑

### 数据库优化

1. **连接池配置**
   - 设置适当的连接池大小
   - 配置连接超时和重试机制

2. **查询优化**
   - 使用数据库索引
   - 实现分页查询
   - 避免N+1查询问题

### API性能

1. **响应缓存**
   - 对静态数据实现缓存机制
   - 使用HTTP缓存头

2. **异步处理**
   - 利用FastAPI的异步特性
   - 对I/O密集型操作使用异步函数

## 安全考虑

### 数据验证

1. **输入验证**
   - 使用Pydantic进行严格的数据验证
   - 实现自定义验证器

2. **SQL注入防护**
   - 使用SQLAlchemy ORM参数化查询
   - 避免动态SQL构建

### 环境安全

1. **敏感信息管理**
   - 使用环境变量存储敏感配置
   - 不在代码中硬编码密码或密钥

2. **容器安全**
   - 使用非root用户运行应用
   - 最小化容器镜像大小