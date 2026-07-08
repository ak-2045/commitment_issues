from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from models.base import Base

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(200))
    avatar_url = Column(String(500))
    bio = Column(Text)
    company = Column(String(200))
    location = Column(String(200))
    public_repos = Column(Integer, default=0)
    followers = Column(Integer, default=0)
    following = Column(Integer, default=0)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
    fetched_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    repositories = relationship('Repository', back_populates='user', cascade='all, delete-orphan')
    contributions = relationship('Contribution', back_populates='user', cascade='all, delete-orphan')
    daily_contributions = relationship('ContributionDaily', back_populates='user', cascade='all, delete-orphan')
    watchlist = relationship('WatchlistItem', back_populates='user', cascade='all, delete-orphan')