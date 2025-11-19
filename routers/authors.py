from typing import List
from fastapi import HTTPException
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from schemas import Author, AuthorCreate
from crud import get_authors, get_author, create_author, update_author, delete_author
from auth import get_current_admin
from database import get_db

router = APIRouter(prefix="/authors", tags=["authors"])

@router.get("/", response_model=List[Author])
def list_authors(db: Session = Depends(get_db)):
    return get_authors(db)

@router.get("/{author_id}", response_model=Author)
def get_author_info(author_id: int, db: Session = Depends(get_db)):
    author = get_author(db, author_id)
    if not author:
        raise HTTPException(404, "Author not found")
    return author

@router.post("/", response_model=Author)
def add_author(author: AuthorCreate, db: Session = Depends(get_db), _ = Depends(get_current_admin)):
    return create_author(db, author)

@router.put("/{author_id}", response_model=Author)
def update_author_info(author_id: int, author: AuthorCreate, db: Session = Depends(get_db), _ = Depends(get_current_admin)):
    updated = update_author(db, author_id, author)
    if not updated:
        raise HTTPException(404, "Author not found")
    return updated

@router.delete("/{author_id}")
def remove_author(author_id: int, db: Session = Depends(get_db), _ = Depends(get_current_admin)):
    deleted = delete_author(db, author_id)
    if deleted:
        return {"detail": "Author deleted"}
    raise HTTPException(404, "Author not found")