from fastapi import FastAPI
from database import engine, Base
from routers import books, authors, genres, users, borrowings

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(users.router)
app.include_router(books.router)
app.include_router(authors.router)
app.include_router(genres.router)
app.include_router(borrowings.router)