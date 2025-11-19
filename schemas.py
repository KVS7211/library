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
    authors: List["Author"]
    genres: List["Genre"]

class AuthorBase(BaseModel):
    name: str
    bio: Optional[str]

class AuthorCreate(AuthorBase):
    pass

class Author(AuthorBase):
    id: int
    books: List[Book]

class GenreBase(BaseModel):
    name: str
    description: Optional[str]

class GenreCreate(GenreBase):
    pass

class Genre(GenreBase):
    id: int
    books: List[Book]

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