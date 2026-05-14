from pydantic import BaseModel, Field
from typing import Optional


class CommonQueryParams(BaseModel):
    """通用分页查询参数"""
    page: int = Field(default=1, ge=1, description="当前页码")
    page_size: int = Field(default=10, ge=1, le=100, description="每页数量")
    
    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size
    
    @property
    def limit(self) -> int:
        return self.page_size
