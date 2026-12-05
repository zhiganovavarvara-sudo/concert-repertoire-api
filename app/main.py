from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Concert Repertoire API",
    description="API для составления и управления концертным репертуаром",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PieceCreate(BaseModel):
    title: str = Field(..., example="Времена года: Весна")
    composer: str = Field(..., example="Антонио Вивальди")
    duration_seconds: int = Field(..., gt=0, example=600)
    genre: str = Field(..., example="Классика")

class Piece(PieceCreate):
    id: int

class ConcertProgram(BaseModel):
    concert_name: str
    pieces: List[Piece]
    total_duration_seconds: int
    total_duration_minutes: float

repertoire_db: List[Piece] = []
current_id = 1

@app.get("/pieces", response_model=List[Piece], summary="Получить список всех произведений")
def get_pieces(genre: Optional[str] = None):
    if genre:
        return [p for p in repertoire_db if p.genre.lower() == genre.lower()]
    return repertoire_db

@app.post("/pieces", response_model=Piece, status_code=201, summary="Добавить произведение в базу")
def add_piece(piece: PieceCreate):
    global current_id
    new_piece = Piece(id=current_id, **piece.model_dump())
    repertoire_db.append(new_piece)
    current_id += 1
    return new_piece

@app.delete("/pieces/{piece_id}", status_code=204, summary="Удалить произведение")
def delete_piece(piece_id: int):
    for i, piece in enumerate(repertoire_db):
        if piece.id == piece_id:
            repertoire_db.pop(i)
            return
    raise HTTPException(status_code=404, detail="Произведение не найдено")

@app.post("/concerts/generate", response_model=ConcertProgram, summary="Сформировать программу концерта по лимиту времени")
def generate_concert(concert_name: str, max_duration_minutes: int, genre: Optional[str] = None):
    max_seconds = max_duration_minutes * 60
    available_pieces = repertoire_db
    if genre:
        available_pieces = [p for p in available_pieces if p.genre.lower() == genre.lower()]
    
    selected_pieces = []
    total_seconds = 0
    
    for piece in available_pieces:
        if total_seconds + piece.duration_seconds <= max_seconds:
            selected_pieces.append(piece)
            total_seconds += piece.duration_seconds
            
    return ConcertProgram(
        concert_name=concert_name,
        pieces=selected_pieces,
        total_duration_seconds=total_seconds,
        total_duration_minutes=round(total_seconds / 60, 2)
    )
