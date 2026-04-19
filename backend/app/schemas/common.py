from typing import Generic, TypeVar
from pydantic import BaseModel, ConfigDict, Field
T = TypeVar("T")

class AppSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True, str_strip_whitespace=True)

class PaginatedResponse(AppSchema, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    pages: int

class SuccessResponse(AppSchema):
    message: str
    success: bool = True
