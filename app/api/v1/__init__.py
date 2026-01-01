from fastapi import APIRouter
from app.api.v1.endpoints import books, authors

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(books.router)
api_router.include_router(authors.router)
