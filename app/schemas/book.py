from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal

class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    author_id: int = Field(..., gt=0)
    isbn: str = Field(..., min_length=10, max_length=20)
    published_year: Optional[int] = Field(None, ge=1450)
    price: Decimal = Field(..., gt=0)
    stock: int = Field(default=0, ge=0)
    description: Optional[str] = None

class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    price: Optional[Decimal] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)
    description: Optional[str] = None

class BookResponse(BaseModel):
    id: int
    title: str
    author_id: int
    isbn: str
    published_year: Optional[int]
    price: Decimal
    stock: int
    description: Optional[str]

    class Config:
        from_attributes = True
