from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserResponse, Token, UserLogin
from app.schemas.response import ResponseModel
from app.core.security import verify_password, create_access_token
from app.core.exceptions import BadRequestException, UnauthorizedException
from datetime import timedelta
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["认证管理"])


@router.post("/register", response_model=ResponseModel, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """用户注册"""
    user_service = UserService(db)
    
    # 检查用户名是否已存在
    existing_user = await user_service.get_user_by_username(user_data.username)
    if existing_user:
        raise BadRequestException("用户名已存在")
    
    # 检查邮箱是否已存在
    existing_email = await user_service.get_user_by_email(user_data.email)
    if existing_email:
        raise BadRequestException("邮箱已被注册")
    
    # 创建用户
    user = await user_service.create_user(user_data)
    
    return ResponseModel(
        code=201,
        message="用户注册成功",
        data=UserResponse.model_validate(user).model_dump()
    )


@router.post("/login", response_model=ResponseModel)
async def login(login_data: UserLogin, db: AsyncSession = Depends(get_db)):
    """用户登录"""
    user_service = UserService(db)
    
    # 查找用户
    user = await user_service.get_user_by_username(login_data.username)
    if not user:
        raise UnauthorizedException("用户名或密码错误")
    
    # 验证密码
    if not verify_password(login_data.password, user.hashed_password):
        raise UnauthorizedException("用户名或密码错误")
    
    # 检查用户是否被禁用
    if not user.is_active:
        raise UnauthorizedException("用户已被禁用")
    
    # 生成访问令牌
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.id},
        expires_delta=access_token_expires
    )
    
    return ResponseModel(
        code=200,
        message="登录成功",
        data={
            "access_token": access_token,
            "token_type": "bearer",
            "user": UserResponse.model_validate(user).model_dump()
        }
    )
