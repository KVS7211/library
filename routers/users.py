from models import User
from auth import get_current_user
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Form
from sqlalchemy.orm import Session
from schemas import UserCreate, UserInDB, Token, UserBase
from crud import create_user, get_user_by_email, get_user, update_user
from auth import verify_password, create_access_token
from database import get_db


router = APIRouter(prefix="/users", tags=["users"])

@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    db_user = get_user_by_email(db, user.email)
    if db_user:
        raise HTTPException(400, "Email already registered")
    return create_user(db, user)

@router.post("/login", response_model=Token)
def login(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = get_user_by_email(db, username)
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    access_token = create_access_token({"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/profile", response_model=UserInDB)
def get_profile(current_user: User = Depends(get_current_user)):
    return current_user

@router.put("/profile", response_model=UserInDB)
def update_profile(user: UserBase, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return update_user(db, current_user.id, user.name)