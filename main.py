from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import models
import database
import os
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Optional, List

load_dotenv()

app = FastAPI(title="Drift & Girls API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

models.Base.metadata.create_all(bind=database.engine)

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pydantic модели
class UserResponse(BaseModel):
    id: int
    telegram_id: int
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    high_score: int
    coins: int
    class Config:
        orm_mode = True

class ScoreUpdate(BaseModel):
    score: int

class CardResponse(BaseModel):
    id: int
    name: str
    image_url: Optional[str]
    rarity: str
    drift_bonus: float
    description: Optional[str]
    class Config:
        orm_mode = True

class UserCardResponse(BaseModel):
    id: int
    user_id: int
    card_id: int
    obtained_at: str
    class Config:
        orm_mode = True

# Эндпоинты
@app.get("/")
def root():
    return {"message": "Drift & Girls API is running"}

@app.get("/user/{telegram_id}", response_model=UserResponse)
def get_or_create_user(telegram_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.telegram_id == telegram_id).first()
    if not user:
        user = models.User(telegram_id=telegram_id)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user

@app.post("/user/{telegram_id}/score")
def update_score(telegram_id: int, score_data: ScoreUpdate, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.telegram_id == telegram_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if score_data.score > user.high_score:
        user.high_score = score_data.score
        db.commit()
    return {"high_score": user.high_score}

@app.get("/cards", response_model=List[CardResponse])
def get_cards(db: Session = Depends(get_db)):
    cards = db.query(models.GirlCard).all()
    return cards

@app.post("/user/{telegram_id}/cards/{card_id}")
def add_card_to_user(telegram_id: int, card_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.telegram_id == telegram_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    card = db.query(models.GirlCard).filter(models.GirlCard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    existing = db.query(models.UserCard).filter(
        models.UserCard.user_id == telegram_id,
        models.UserCard.card_id == card_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Card already owned")
    user_card = models.UserCard(user_id=telegram_id, card_id=card_id)
    db.add(user_card)
    db.commit()
    return {"status": "ok"}

@app.get("/user/{telegram_id}/cards", response_model=List[UserCardResponse])
def get_user_cards(telegram_id: int, db: Session = Depends(get_db)):
    user_cards = db.query(models.UserCard).filter(models.UserCard.user_id == telegram_id).all()
    return user_cards