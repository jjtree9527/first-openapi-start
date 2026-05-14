from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserUpdate, UserResponse, Token, UserLogin
from app.schemas.response import ResponseModel, PageResponseModel
from app.schemas.common import CommonQueryParams
from app.core.security import verify_password, create_access_token
from app.core.dependencies import get_current_active_user
from app.core.exceptions import NotFoundException, BadRequestException
from datetime import timedelta
from app.core.config import settings

router = APIRouter(prefix="/users", tags=["用户管理"])


@router.post("", response_model=ResponseModel, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """创建用户"""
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
        message="用户创建成功",
        data=UserResponse.model_validate(user).model_dump()
    )


@router.get("", response_model=ResponseModel)
async def get_users(
    query: CommonQueryParams = Depends(),
    db: AsyncSession = Depends(get_db),
    current_user: Token = Depends(get_current_active_user)
):
    """获取用户列表（需要认证）"""
    user_service = UserService(db)
    
    users = await user_service.get_users(skip=query.offset, limit=query.limit)
    total = await user_service.count_users()
    
    return ResponseModel(
        code=200,
        message="获取用户列表成功",
        data=[UserResponse.model_validate(user).model_dump() for user in users]
    )


@router.get("/{user_id}", response_model=ResponseModel)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    """获取单个用户"""
    user_service = UserService(db)
    user = await user_service.get_user_by_id(user_id)
    
    if not user:
        raise NotFoundException("用户不存在")
    
    return ResponseModel(
        code=200,
        message="获取用户成功",
        data=UserResponse.model_validate(user).model_dump()
    )


@router.put("/{user_id}", response_model=ResponseModel)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: Token = Depends(get_current_active_user)
):
    """更新用户（需要认证）"""
    user_service = UserService(db)
    
    user = await user_service.get_user_by_id(user_id)
    if not user:
        raise NotFoundException("用户不存在")
    
    # 如果更新用户名，检查新用户名是否已被使用
    if user_data.username and user_data.username != user.username:
        existing_user = await user_service.get_user_by_username(user_data.username)
        if existing_user:
            raise BadRequestException("用户名已存在")
    
    # 如果更新邮箱，检查新邮箱是否已被使用
    if user_data.email and user_data.email != user.email:
        existing_email = await user_service.get_user_by_email(user_data.email)
        if existing_email:
            raise BadRequestException("邮箱已被注册")
    
    updated_user = await user_service.update_user(user_id, user_data)
    
    return ResponseModel(
        code=200,
        message="用户更新成功",
        data=UserResponse.model_validate(updated_user).model_dump()
    )


@router.delete("/{user_id}", response_model=ResponseModel)
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: Token = Depends(get_current_active_user)
):
    """删除用户（需要认证）"""
    user_service = UserService(db)
    
    success = await user_service.delete_user(user_id)
    if not success:
        raise NotFoundException("用户不存在")
    
    return ResponseModel(
        code=200,
        message="用户删除成功"
    )
