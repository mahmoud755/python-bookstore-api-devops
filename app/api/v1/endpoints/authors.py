from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.author import Author
from app.schemas.author import AuthorCreate, AuthorResponse, AuthorWithBooks
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/authors", tags=["authors"])

@router.get("", response_model=list[AuthorResponse])
def list_authors(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all authors."""
    authors = db.query(Author).offset(skip).limit(limit).all()
    return authors

@router.get("/{author_id}", response_model=AuthorWithBooks)
def get_author(author_id: int, db: Session = Depends(get_db)):
    """Get an author with all their books."""
    author = db.query(Author).filter(Author.id == author_id).first()
    if not author:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Author not found"
        )
    return author

@router.post("", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
def create_author(author: AuthorCreate, db: Session = Depends(get_db)):
    """Create a new author."""
    db_author = Author(**author.dict())
    db.add(db_author)
    db.commit()
    db.refresh(db_author)
    logger.info(f"Created author: {db_author.name}")
    return db_author

@router.put("/{author_id}", response_model=AuthorResponse)
def update_author(author_id: int, author: AuthorCreate, db: Session = Depends(get_db)):
    """Update an author."""
    db_author = db.query(Author).filter(Author.id == author_id).first()
    if not db_author:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Author not found"
        )
    
    for key, value in author.dict(exclude_unset=True).items():
        setattr(db_author, key, value)
    
    db.add(db_author)
    db.commit()
    db.refresh(db_author)
    return db_author

@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_author(author_id: int, db: Session = Depends(get_db)):
    """Delete an author."""
    db_author = db.query(Author).filter(Author.id == author_id).first()
    if not db_author:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Author not found"
        )
    
    db.delete(db_author)
    db.commit()
    logger.info(f"Deleted author: {author_id}")
    return None
