from typing import List
from fastapi import HTTPException
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from schemas import Book, BookCreate, BookFull
from crud import get_books, get_book, create_book, update_book, delete_book, search_books
from auth import get_current_admin
from database import get_db

router = APIRouter(prefix="/books", tags=["books"])

@router.get("/", response_model=List[BookFull])
def list_books(db: Session = Depends(get_db)):
    return get_books(db)

@router.get("/{book_id}", response_model=BookFull)
def get_book_info(book_id: int, db: Session = Depends(get_db)):
    book = get_book(db, book_id)
    if not book:
        raise HTTPException(404, "Book not found")
    return book

@router.post("/", response_model=BookFull)
def add_book(book: BookCreate, db: Session = Depends(get_db), _ = Depends(get_current_admin)):
    return create_book(db, book)

@router.put("/{book_id}", response_model=BookFull)
def update_book_info(book_id: int, book: BookCreate, db: Session = Depends(get_db), _ = Depends(get_current_admin)):
    updated = update_book(db, book_id, book)
    if not updated:
        raise HTTPException(404, "Book not found")
    return updated

@router.delete("/{book_id}")
def remove_book(book_id: int, db: Session = Depends(get_db), _ = Depends(get_current_admin)):
    deleted = delete_book(db, book_id)
    if not deleted:
        raise HTTPException(404, "Book not found")
    return {"detail": "Book deleted"}

@router.get("/search", response_model=List[BookFull])
def search(title: str = Query(None), author: str = Query(None), genre: str = Query(None), year: int = Query(None), db: Session = Depends(get_db)):
    return search_books(db, title, author, genre, year)