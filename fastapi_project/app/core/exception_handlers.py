from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from app.core.exceptions import AppException, HTTPException
from app.schemas.response import ResponseModel
import traceback


def register_exceptions(app: FastAPI):
    """注册全局异常处理器"""
    
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        """应用异常处理"""
        return JSONResponse(
            status_code=exc.code,
            content=ResponseModel(
                code=exc.code,
                message=exc.message,
                data=exc.data
            ).model_dump()
        )
    
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        """HTTP异常处理"""
        return JSONResponse(
            status_code=exc.status_code,
            content=ResponseModel(
                code=exc.status_code,
                message=exc.message,
                data=exc.data
            ).model_dump()
        )
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        """请求参数验证异常处理"""
        errors = []
        for error in exc.errors():
            errors.append({
                "field": ".".join(map(str, error["loc"])),
                "message": error["msg"],
                "type": error["type"]
            })
        
        return JSONResponse(
            status_code=422,
            content=ResponseModel(
                code=422,
                message="请求参数验证失败",
                data={"errors": errors}
            ).model_dump()
        )
    
    @app.exception_handler(ValidationError)
    async def pydantic_validation_exception_handler(request: Request, exc: ValidationError):
        """Pydantic验证异常处理"""
        return JSONResponse(
            status_code=422,
            content=ResponseModel(
                code=422,
                message="数据验证失败",
                data={"errors": exc.errors()}
            ).model_dump()
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """通用异常处理"""
        # 生产环境不返回详细错误信息
        if settings.DEBUG:
            error_detail = {
                "type": type(exc).__name__,
                "message": str(exc),
                "traceback": traceback.format_exc()
            }
        else:
            error_detail = {
                "type": type(exc).__name__,
                "message": "Internal Server Error"
            }
        
        return JSONResponse(
            status_code=500,
            content=ResponseModel(
                code=500,
                message="服务器内部错误",
                data=error_detail
            ).model_dump()
        )
