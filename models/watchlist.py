from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base

class WatchlistItem(Base):
    __tablename__ = 'watchlist'
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    repo_full_name = Column(String(300), nullable=False)
    repo_url = Column(String(500), nullable=False)
    description = Column(Text)
    primary_language = Column(String(100))
    stars = Column(Integer, default=0)
    forks = Column(Integer, default=0)
    difficulty_level = Column(String(50))
    added_at = Column(DateTime, default=datetime.utcnow)
    user = relationship('User', back_populates='watchlist')