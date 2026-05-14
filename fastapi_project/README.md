# FastAPI 基础项目

这是一个基于 FastAPI 的基础项目结构，包含了完整的用户认证、增删改查、全局异常处理等功能。

## 项目结构

```
fastapi_project/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── auth.py          # 认证相关接口（登录、注册）
│   │       └── users.py         # 用户管理接口
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py            # 应用配置
│   │   ├── database.py          # 数据库连接
│   │   ├── dependencies.py      # 依赖注入
│   │   ├── exception_handlers.py # 全局异常处理
│   │   ├── exceptions.py        # 自定义异常类
│   │   └── security.py          # 安全相关（密码加密、JWT）
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py              # 用户模型
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── common.py            # 通用Schema
│   │   ├── response.py          # 响应规范
│   │   └── user.py              # 用户相关Schema
│   ├── services/
│   │   ├── __init__.py
│   │   └── user_service.py      # 用户服务层
│   └── __init__.py
├── tests/
│   └── __init__.py
├── main.py                      # 应用入口
├── requirements.txt             # 依赖包
├── .env.example                 # 环境变量示例
└── README.md                    # 项目说明
```

## 功能特性

### 1. 统一响应规范
所有接口返回统一的响应格式：
```json
{
    "code": 200,
    "message": "success",
    "data": {}
}
```

### 2. 全局异常处理
- 自定义异常类（NotFoundException, UnauthorizedException等）
- 请求参数验证异常处理
- 通用异常捕获

### 3. 用户认证
- JWT Token 认证
- 密码加密存储（bcrypt）
- 登录/注册接口

### 4. 用户管理（CRUD）
- 创建用户
- 获取用户列表（分页）
- 获取单个用户
- 更新用户
- 删除用户

### 5. 异步数据库操作
- SQLAlchemy 异步支持
- SQLite 默认配置（可切换其他数据库）

## 快速开始

### 1. 安装依赖

```bash
cd fastapi_project
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，修改配置（特别是 SECRET_KEY）
```

### 3. 启动服务

```bash
# 开发模式
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 或者直接运行
python main.py
```

### 4. 访问文档

启动后访问以下地址查看 API 文档：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API 接口

### 认证接口

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/v1/auth/register | 用户注册 |
| POST | /api/v1/auth/login | 用户登录 |

### 用户管理接口

| 方法 | 路径 | 描述 | 需要认证 |
|------|------|------|----------|
| GET | /api/v1/users | 获取用户列表 | ✅ |
| GET | /api/v1/users/{user_id} | 获取单个用户 | ❌ |
| POST | /api/v1/users | 创建用户 | ❌ |
| PUT | /api/v1/users/{user_id} | 更新用户 | ✅ |
| DELETE | /api/v1/users/{user_id} | 删除用户 | ✅ |

## 使用示例

### 1. 用户注册

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123"
  }'
```

### 2. 用户登录

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "password123"
  }'
```

返回的 `access_token` 用于后续需要认证的接口。

### 3. 获取用户列表（需要认证）

```bash
curl -X GET "http://localhost:8000/api/v1/users?page=1&page_size=10" \
  -H "Authorization: Bearer <your_access_token>"
```

### 4. 创建用户

```bash
curl -X POST "http://localhost:8000/api/v1/users" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newuser",
    "email": "newuser@example.com",
    "password": "password123"
  }'
```

## 扩展建议

1. **数据库迁移**: 集成 Alembic 进行数据库版本管理
2. **缓存**: 添加 Redis 缓存支持
3. **日志**: 配置结构化日志记录
4. **测试**: 编写单元测试和集成测试
5. **Docker**: 容器化部署
6. **CI/CD**: 配置自动化部署流程

## 注意事项

- 生产环境务必修改 `SECRET_KEY` 为强随机字符串
- 生产环境应关闭 `DEBUG` 模式
- 生产环境应配置合适的 CORS 策略
- 建议使用 PostgreSQL 等生产级数据库
