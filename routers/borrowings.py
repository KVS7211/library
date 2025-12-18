from typing import List
from models import User
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from schemas import Borrowing, BorrowingCreate, BorrowingWithBook
from crud import borrow_book, return_book, get_user_borrowings
from auth import get_current_user
from database import get_db

router = APIRouter(prefix="/borrowings", tags=["borrowings"])

@router.post("/", response_model=Borrowing)
def issue_book(borrowing: BorrowingCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return borrow_book(db, borrowing, current_user.id)

@router.post("/{borrowing_id}/return", response_model=Borrowing)
def return_book_item(borrowing_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return return_book(db, borrowing_id, current_user.id)

@router.get("/history", response_model=List[Borrowing])
def get_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_user_borrowings(db, current_user.id)

@router.get("/user-borrowings", response_model=List[BorrowingWithBook])
def get_user_borrowings_endpoint(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_user_borrowings(db, current_user.id)