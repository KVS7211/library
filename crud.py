from auth import get_password_hash
from sqlalchemy.orm import Session
from models import Book, Author, Genre, User, Borrowing
from schemas import BookCreate, AuthorCreate, GenreCreate, UserCreate, BorrowingCreate
from datetime import timedelta, datetime
from fastapi import HTTPException

# User CRUD
def create_user(db: Session, user: UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = User(email=user.email, hashed_password=hashed_password, name=user.name)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def update_user(db: Session, user_id: int, name: str):
    db_user = get_user(db, user_id)
    if db_user:
        db_user.name = name
        db.commit()
        db.refresh(db_user)
    return db_user

# Book CRUD
def get_books(db: Session):
    return db.query(Book).all()

def get_book(db: Session, book_id: int):
    return db.query(Book).filter(Book.id == book_id).first()

def create_book(db: Session, book: BookCreate):
    db_book = Book(**book.dict(exclude={"author_ids", "genre_ids"}))
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    # Add authors and genres
    for author_id in book.author_ids:
        author = db.query(Author).filter(Author.id == author_id).first()
        if author:
            db_book.authors.append(author)
    for genre_id in book.genre_ids:
        genre = db.query(Genre).filter(Genre.id == genre_id).first()
        if genre:
            db_book.genres.append(genre)
    db.commit()
    return db_book

def update_book(db: Session, book_id: int, book: BookCreate):
    db_book = get_book(db, book_id)
    if db_book:
        for key, value in book.dict(exclude_unset=True).items():
            if key not in ["author_ids", "genre_ids"]:
                setattr(db_book, key, value)
        # Update authors and genres if provided
        if "author_ids" in book.dict():
            db_book.authors = [db.query(Author).filter(Author.id == aid).first() for aid in book.author_ids if aid]
        if "genre_ids" in book.dict():
            db_book.genres = [db.query(Genre).filter(Genre.id == gid).first() for gid in book.genre_ids if gid]
        db.commit()
        db.refresh(db_book)
    return db_book

def delete_book(db: Session, book_id: int):
    db_book = get_book(db, book_id)
    if db_book:
        db.delete(db_book)
        db.commit()
    return db_book

def search_books(db: Session, title: str = None, author: str = None, genre: str = None, year: int = None):
    query = db.query(Book)
    if title:
        query = query.filter(Book.title.ilike(f"%{title}%"))
    if year:
        query = query.filter(Book.year == year)
    if author:
        query = query.join(Book.authors).filter(Author.name.ilike(f"%{author}%"))
    if genre:
        query = query.join(Book.genres).filter(Genre.name.ilike(f"%{genre}%"))
    return query.all()

# Author CRUD
def get_authors(db: Session):
    return db.query(Author).all()

def get_author(db: Session, author_id: int):
    return db.query(Author).filter(Author.id == author_id).first()

def create_author(db: Session, author: AuthorCreate):
    db_author = Author(**author.dict())
    db.add(db_author)
    db.commit()
    db.refresh(db_author)
    return db_author

def update_author(db: Session, author_id: int, author: AuthorCreate):
    db_author = get_author(db, author_id)
    if db_author:
        for key, value in author.dict(exclude_unset=True).items():
            setattr(db_author, key, value)
        db.commit()
        db.refresh(db_author)
    return db_author

def delete_author(db: Session, author_id: int):
    db_author = get_author(db, author_id)
    if db_author and not db_author.books:
        db.delete(db_author)
        db.commit()
        return db_author
    raise HTTPException(400, "Author has associated books")

# Genre CRUD
def get_genres(db: Session):
    return db.query(Genre).all()

def create_genre(db: Session, genre: GenreCreate):
    db_genre = Genre(**genre.dict())
    db.add(db_genre)
    db.commit()
    db.refresh(db_genre)
    return db_genre

def update_genre(db: Session, genre_id: int, genre: GenreCreate):
    db_genre = db.query(Genre).filter(Genre.id == genre_id).first()
    if db_genre:
        for key, value in genre.dict(exclude_unset=True).items():
            setattr(db_genre, key, value)
        db.commit()
        db.refresh(db_genre)
    return db_genre

def delete_genre(db: Session, genre_id: int):
    db_genre = db.query(Genre).filter(Genre.id == genre_id).first()
    if db_genre and not db_genre.books:
        db.delete(db_genre)
        db.commit()
        return db_genre
    raise HTTPException(400, "Genre has associated books")

# Borrowing CRUD
def borrow_book(db: Session, borrowing: BorrowingCreate, user_id: int):
    book = get_book(db, borrowing.book_id)
    if not book or book.available_copies <= 0:
        raise HTTPException(400, "Book not available")
    # Check user has no overdue
    overdue = db.query(Borrowing).filter(Borrowing.user_id == user_id, Borrowing.status == "overdue").first()
    if overdue:
        raise HTTPException(400, "You have overdue books")
    db_borrowing = Borrowing(user_id=user_id, book_id=borrowing.book_id, due_date=datetime.utcnow() + timedelta(days=14))
    book.available_copies -= 1
    db.add(db_borrowing)
    db.commit()
    db.refresh(db_borrowing)
    return db_borrowing

def return_book(db: Session, borrowing_id: int, user_id: int):
    borrowing = db.query(Borrowing).filter(Borrowing.id == borrowing_id, Borrowing.user_id == user_id).first()
    if not borrowing or borrowing.return_date:
        raise HTTPException(400, "Invalid borrowing")
    borrowing.return_date = datetime.utcnow()
    borrowing.status = "returned"
    if borrowing.return_date > borrowing.due_date:
        borrowing.status = "overdue"  # But still returned
    book = get_book(db, borrowing.book_id)
    book.available_copies += 1
    db.commit()
    return borrowing

def get_user_borrowings(db: Session, user_id: int):
    return db.query(Borrowing).filter(Borrowing.user_id == user_id).all()