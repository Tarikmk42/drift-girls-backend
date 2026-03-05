from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
import datetime

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True, nullable=False)
    username = Column(String, nullable=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    high_score = Column(Integer, default=0)
    coins = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    cards = relationship("UserCard", back_populates="user")

class GirlCard(Base):
    __tablename__ = 'girl_cards'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    image_url = Column(String)
    rarity = Column(String, default='common')
    drift_bonus = Column(Float, default=1.0)
    description = Column(String, nullable=True)

    user_cards = relationship("UserCard", back_populates="card")

class UserCard(Base):
    __tablename__ = 'user_cards'
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.telegram_id'))
    card_id = Column(Integer, ForeignKey('girl_cards.id'))
    obtained_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="cards")
    card = relationship("GirlCard", back_populates="user_cards")