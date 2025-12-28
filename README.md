# FastAPI单词学习项目

一个基于FastAPI的单词学习RESTful API项目，支持单词检索和学习进度跟踪。项目采用现代Python技术栈，包含完整的数据库集成、日志记录、错误处理和Docker容器化支持。

## 功能特性

- 🚀 **高性能**: 基于FastAPI框架，支持异步处理
- 📚 **单词学习**: 智能单词选择算法，优化学习效果
- 🗄️ **数据库集成**: PostgreSQL数据库，支持数据迁移
- 📝 **自动文档**: 自动生成Swagger UI和ReDoc API文档
- 🐳 **容器化**: 完整的Docker和Docker Compose支持
- 🔍 **日志记录**: 结构化日志记录和监控
- ⚡ **类型安全**: 使用Pydantic进行数据验证
- 🧪 **测试覆盖**: 单元测试和属性测试

## 项目结构

```
fastapi-project/
├── app/                           # 应用主目录
│   ├── __init__.py
│   ├── main.py                   # FastAPI应用入口
│   ├── config.py                 # 配置管理
│   ├── database.py               # 数据库连接
│   ├── models/                   # SQLAlchemy数据模型
│   │   ├── __init__.py
│   │   └── word.py              # 单词模型
│   ├── schemas/                  # Pydantic数据模式
│   │   ├── __init__.py
│   │   └── word.py              # 单词模式
│   ├── routers/                  # API路由
│   │   ├── __init__.py
│   │   └── words.py             # 单词路由
│   ├── services/                 # 业务逻辑层
│   │   ├── __init__.py
│   │   └── word_service.py      # 单词服务
│   ├── middleware/               # 中间件
│   │   ├── __init__.py
│   │   └── logging_middleware.py
│   └── utils/                    # 工具函数
│       ├── __init__.py
│       ├── exceptions.py        # 自定义异常
│       ├── exception_handlers.py # 异常处理器
│       └── logging_config.py    # 日志配置
├── tests/                        # 测试文件
│   ├── __init__.py
│   └── test_database_properties.py
├── alembic/                      # 数据库迁移
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
├── logs/                         # 日志文件目录
├── requirements.txt              # Python依赖
├── Dockerfile                    # Docker镜像构建
├── docker-compose.yml           # Docker编排配置
├── docker-compose.prod.yml      # 生产环境Docker配置
├── alembic.ini                  # Alembic配置
├── .env.example                 # 环境变量示例
└── README.md                    # 项目说明
```

## 快速开始

### 方式一：本地开发环境

#### 1. 克隆项目

```bash
git clone <repository-url>
cd fastapi-word-learning
```

#### 2. 创建虚拟环境

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 或
.venv\Scripts\activate     # Windows
```

#### 3. 安装依赖

```bash
pip install -r requirements.txt
```

#### 4. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库连接等参数
```

#### 5. 设置数据库

确保PostgreSQL服务运行，然后执行数据库迁移：

```bash
# 初始化数据库迁移（如果是首次运行）
alembic upgrade head

# 或者使用提供的迁移脚本
python migrate.py
```

#### 6. 运行应用

```bash
# 开发模式（自动重载）
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 或者使用提供的运行脚本
python run.py
```

### 方式二：Docker容器化部署

#### 1. 使用Docker Compose（推荐）

```bash
# 启动所有服务（应用 + 数据库）
docker-compose up -d

# 查看日志
docker-compose logs -f app

# 停止服务
docker-compose down
```

#### 2. 生产环境部署

```bash
# 使用生产配置
docker-compose -f docker-compose.prod.yml up -d
```

#### 3. 开发环境（包含pgAdmin）

```bash
# 启动开发环境（包含数据库管理工具）
docker-compose --profile dev up -d
```

## API文档

应用启动后，可以通过以下地址访问API文档：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### 主要API端点

| 方法 | 端点 | 描述 |
|------|------|------|
| GET | `/` | 根端点，返回应用信息 |
| GET | `/health` | 健康检查端点 |
| GET | `/api/v1/words/previous/{word_id}` | 获取指定ID的单词（上一页功能） |
| POST | `/api/v1/words/next/{word_id}` | 更新学习时间并获取下一个单词 |
| GET | `/api/v1/words/study/next` | 获取下一个需要学习的单词 |

### API使用示例

#### 获取单词信息

```bash
curl -X GET "http://localhost:8000/api/v1/words/previous/word123" \
     -H "accept: application/json"
```

#### 学习单词并获取下一个

```bash
curl -X POST "http://localhost:8000/api/v1/words/next/word123" \
     -H "accept: application/json"
```

## 环境变量配置

| 变量名 | 描述 | 默认值 | 必需 |
|--------|------|--------|------|
| **数据库配置** |
| `POSTGRES_SERVER` | PostgreSQL服务器地址 | `localhost` | ✅ |
| `POSTGRES_PORT` | PostgreSQL端口 | `5432` | ✅ |
| `POSTGRES_DB` | 数据库名称 | `postgres` | ✅ |
| `POSTGRES_USER` | 数据库用户名 | `postgres` | ✅ |
| `POSTGRES_PASSWORD` | 数据库密码 | `yourpassword` | ✅ |
| **应用配置** |
| `ENVIRONMENT` | 运行环境 | `development` | ✅ |
| `DEBUG` | 调试模式 | `false` | ❌ |
| `LOG_LEVEL` | 日志级别 | `INFO` | ❌ |
| `SECRET_KEY` | 应用密钥（生产环境必需） | - | 🔶 |
| **服务器配置** |
| `HOST` | 服务器绑定地址 | `0.0.0.0` | ❌ |
| `PORT` | 服务器端口 | `8000` | ❌ |
| **API配置** |
| `API_V1_PREFIX` | API v1路径前缀 | `/api/v1` | ❌ |
| `PROJECT_NAME` | 项目名称 | `单词学习API` | ❌ |
| `VERSION` | API版本 | `1.0.0` | ❌ |

### 环境配置文件

项目支持多环境配置：

- `.env` - 开发环境配置
- `.env.testing` - 测试环境配置  
- `.env.production` - 生产环境配置

## 开发指南

### 项目架构

项目采用分层架构设计：

1. **API层** (`routers/`) - FastAPI路由和端点定义
2. **服务层** (`services/`) - 业务逻辑处理
3. **数据访问层** (`models/`) - SQLAlchemy模型和数据库操作
4. **数据传输层** (`schemas/`) - Pydantic数据验证模式
5. **配置层** (`config.py`) - 环境变量和配置管理

### 代码规范

- 使用Python类型提示
- 遵循PEP 8代码风格
- 使用Pydantic进行数据验证
- 实现全面的错误处理
- 添加详细的文档字符串

### 数据库操作

项目使用Alembic进行数据库迁移管理：

```bash
# 创建新的迁移
alembic revision --autogenerate -m "描述变更"

# 应用迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1
```

## 测试

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_database_properties.py

# 运行测试并显示覆盖率
pytest --cov=app

# 运行属性测试（更多迭代）
pytest tests/test_database_properties.py -v
```

### 测试策略

项目采用双重测试方法：

1. **单元测试** - 验证特定示例、边界情况和错误条件
2. **属性测试** - 使用Hypothesis验证通用属性在所有输入中都成立

## 日志记录

应用包含完整的日志记录系统：

- **访问日志**: 记录所有HTTP请求
- **应用日志**: 记录业务逻辑和错误
- **错误日志**: 记录异常和错误信息

日志文件位置：
- `logs/access.log` - 访问日志
- `logs/app.log` - 应用日志  
- `logs/error.log` - 错误日志

## 监控和健康检查

### 健康检查端点

```bash
curl http://localhost:8000/health
```

响应示例：
```json
{
  "status": "healthy",
  "environment": "development",
  "timestamp": "2023-12-28T10:30:00.000Z",
  "version": "1.0.0"
}
```

### Docker健康检查

Docker容器包含内置健康检查，自动监控应用状态。

## 部署

### Docker部署

#### 开发环境
```bash
docker-compose up -d
```

#### 生产环境
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### 环境变量配置

生产环境部署时，请确保：

1. 设置强密码和安全的`SECRET_KEY`
2. 禁用调试模式 (`DEBUG=false`)
3. 使用适当的日志级别 (`LOG_LEVEL=WARNING`)
4. 配置外部PostgreSQL数据库
5. 设置适当的CORS策略

## 故障排除

### 常见问题

1. **数据库连接失败**
   ```bash
   # 检查数据库服务状态
   docker-compose ps db
   
   # 查看数据库日志
   docker-compose logs db
   ```

2. **应用启动失败**
   ```bash
   # 查看应用日志
   docker-compose logs app
   
   # 检查环境变量配置
   docker-compose config
   ```

3. **端口冲突**
   ```bash
   # 修改docker-compose.yml中的端口映射
   ports:
     - "8001:8000"  # 使用不同的主机端口
   ```

### 日志调试

```bash
# 实时查看所有日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f app

# 查看最近的日志
docker-compose logs --tail=100 app
```

## 贡献指南

1. Fork项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建Pull Request

## 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 联系方式

如有问题或建议，请通过以下方式联系：

- 创建Issue: [GitHub Issues](https://github.com/your-repo/issues)
- 邮件: your-email@example.com

## 更新日志

### v1.0.0 (2023-12-28)
- 初始版本发布
- 实现基本的单词学习API
- 添加Docker容器化支持
- 完整的测试覆盖