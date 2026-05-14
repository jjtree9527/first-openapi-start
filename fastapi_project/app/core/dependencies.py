from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from app.core.config import settings
from app.core.security import decode_access_token
from app.schemas.user import TokenData
from app.core.exceptions import UnauthorizedException

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")


async def get_current_user(token: str = Depends(oauth2_scheme)) -> TokenData:
    """获取当前用户"""
    credentials_exception = UnauthorizedException("无法验证凭据")
    
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    username: str = payload.get("sub")
    user_id: int = payload.get("user_id")
    
    if username is None:
        raise credentials_exception
    
    return TokenData(username=username, user_id=user_id)


async def get_current_active_user(current_user: TokenData = Depends(get_current_user)) -> TokenData:
    """获取当前活跃用户（可扩展检查用户是否被禁用）"""
    # 这里可以添加检查用户是否被禁用的逻辑
    return current_user
