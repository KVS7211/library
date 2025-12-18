from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class UserBase(BaseModel):
    email: str
    name: str

class UserCreate(UserBase):
    password: str

class UserInDB(UserBase):
    id: int
    role: str

class Token(BaseModel):
    access_token: str
    token_type: str

# Base schemas without relationships
class BookBase(BaseModel):
    title: str
    year: int
    isbn: str
    available_copies: int
    total_copies: int

class BookCreate(BookBase):
    author_ids: List[int]
    genre_ids: List[int]

class Book(BookBase):
    id: int
    
    class Config:
        from_attributes = True

# Simple Author without books (for use in Book response)
class AuthorSimple(BaseModel):
    id: int
    name: str
    bio: Optional[str] = None
    
    class Config:
        from_attributes = True

# Full Author with books (only for specific endpoints)
class AuthorBase(BaseModel):
    name: str
    bio: Optional[str] = None

class AuthorCreate(AuthorBase):
    pass

class Author(AuthorBase):
    id: int
    
    class Config:
        from_attributes = True

# Simple Genre without books (for use in Book response)
class GenreSimple(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    
    class Config:
        from_attributes = True

# Full Genre with books (only for specific endpoints)
class GenreBase(BaseModel):
    name: str
    description: Optional[str] = None

class GenreCreate(GenreBase):
    pass

class Genre(GenreBase):
    id: int
    
    class Config:
        from_attributes = True

# Book with relationships (for full response)
class BookFull(BookBase):
    id: int
    authors: List[AuthorSimple]
    genres: List[GenreSimple]
    
    class Config:
        from_attributes = True

class BorrowingBase(BaseModel):
    book_id: int

class BorrowingCreate(BorrowingBase):
    pass

class Borrowing(BorrowingBase):
    id: int
    user_id: int
    issue_date: datetime
    due_date: datetime
    return_date: Optional[datetime]
    status: str
    
    class Config:
        from_attributes = True

class BorrowingWithBook(Borrowing):
    book: Optional[BookFull] = None
    
    class Config:
        from_attributes = True