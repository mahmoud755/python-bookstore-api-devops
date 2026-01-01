from pydantic import BaseModel, Field
from typing import Optional, List
from app.schemas.book import BookResponse

class AuthorCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    biography: Optional[str] = None
    birth_year: Optional[int] = Field(None, ge=1800)

class AuthorResponse(BaseModel):
    id: int
    name: str
    biography: Optional[str]
    birth_year: Optional[int]

    class Config:
        from_attributes = True

class AuthorWithBooks(AuthorResponse):
    books: List["BookResponse"] = []
