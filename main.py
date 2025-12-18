from fastapi import FastAPI
from database import engine, Base
from routers import books, authors, genres, users, borrowings
from fastapi.middleware.cors import CORSMiddleware



Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
  CORSMiddleware,
  allow_origins=["http://127.0.0.1:5500", "http://localhost", "http://127.0.0.1:5000", "http://127.0.0.1:8080", "http://localhost:5500"], 
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)
app.include_router(users.router)
app.include_router(books.router)
app.include_router(authors.router)
app.include_router(genres.router)
app.include_router(borrowings.router)