from typing import List
from fastapi import HTTPException
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from schemas import Genre, GenreCreate
from crud import get_genres, create_genre, update_genre, delete_genre
from auth import get_current_admin
from database import get_db

router = APIRouter(prefix="/genres", tags=["genres"])

@router.get("/", response_model=List[Genre])
def list_genres(db: Session = Depends(get_db)):
    return get_genres(db)

@router.post("/", response_model=Genre)
def add_genre(genre: GenreCreate, db: Session = Depends(get_db), _ = Depends(get_current_admin)):
    return create_genre(db, genre)

@router.put("/{genre_id}", response_model=Genre)
def update_genre_info(genre_id: int, genre: GenreCreate, db: Session = Depends(get_db), _ = Depends(get_current_admin)):
    updated = update_genre(db, genre_id, genre)
    if not updated:
        raise HTTPException(404, "Genre not found")
    return updated

@router.delete("/{genre_id}")
def remove_genre(genre_id: int, db: Session = Depends(get_db), _ = Depends(get_current_admin)):
    deleted = delete_genre(db, genre_id)
    if deleted:
        return {"detail": "Genre deleted"}
    raise HTTPException(404, "Genre not found")