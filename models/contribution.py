from sqlalchemy import Column, Integer, String, DateTime, Date, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base

class Contribution(Base):
    __tablename__ = 'contributions'
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    type = Column(String(50), nullable=False)
    repo_name = Column(String(200), nullable=False)
    title = Column(String(500))
    state = Column(String(50))
    created_at = Column(DateTime, nullable=False)
    lines_added = Column(Integer)
    lines_deleted = Column(Integer)
    user = relationship('User', back_populates='contributions')

class ContributionDaily(Base):
    __tablename__ = 'contribution_daily'
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    date = Column(Date, nullable=False)
    commit_count = Column(Integer, default=0)
    user = relationship('User', back_populates='daily_contributions')