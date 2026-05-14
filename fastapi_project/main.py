from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import api_router
from app.core.exception_handlers import register_exceptions
from app.core.config import settings
from app.models.user import Base
from app.core.database import engine


def create_app() -> FastAPI:
    """创建FastAPI应用"""
    
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="FastAPI 基础项目结构",
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # 配置CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 生产环境应该指定具体域名
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # 注册异常处理器
    register_exceptions(app)
    
    # 注册路由
    app.include_router(api_router, prefix="/api/v1")
    
    @app.on_event("startup")
    async def startup_event():
        """应用启动时执行"""
        # 创建数据库表
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} 已启动")
    
    @app.on_event("shutdown")
    async def shutdown_event():
        """应用关闭时执行"""
        print(f"👋 {settings.APP_NAME} 正在关闭")
    
    @app.get("/", tags=["健康检查"])
    async def root():
        """根路径"""
        return {
            "name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "status": "running"
        }
    
    @app.get("/health", tags=["健康检查"])
    async def health_check():
        """健康检查接口"""
        return {"status": "healthy"}
    
    return app


# 创建应用实例
app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
