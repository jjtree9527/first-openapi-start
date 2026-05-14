from app.schemas.response import ResponseModel, PageResponseModel
from app.core.config import settings


class HTTPException(Exception):
    """自定义HTTP异常"""
    def __init__(self, status_code: int, message: str, data: any = None):
        self.status_code = status_code
        self.message = message
        self.data = data


class AppException(Exception):
    """应用异常基类"""
    def __init__(self, code: int = 500, message: str = "Internal Server Error", data: any = None):
        self.code = code
        self.message = message
        self.data = data


class NotFoundException(AppException):
    """资源未找到异常"""
    def __init__(self, message: str = "Resource not found"):
        super().__init__(code=404, message=message)


class UnauthorizedException(AppException):
    """未授权异常"""
    def __init__(self, message: str = "Unauthorized"):
        super().__init__(code=401, message=message)


class ForbiddenException(AppException):
    """禁止访问异常"""
    def __init__(self, message: str = "Forbidden"):
        super().__init__(code=403, message=message)


class BadRequestException(AppException):
    """请求错误异常"""
    def __init__(self, message: str = "Bad Request"):
        super().__init__(code=400, message=message)
