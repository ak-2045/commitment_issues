from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from models.base import Base

class Repository(Base):
    __tablename__ = 'repositories'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    name = Column(String(200), nullable=False)
    full_name = Column(String(300), nullable=False)
    description = Column(Text)
    is_fork = Column(Boolean, default=False)
    is_private = Column(Boolean, default=False)
    html_url = Column(String(500))
    primary_language = Column(String(100))
    languages = Column(JSON)
    stars_count = Column(Integer, default=0)
    forks_count = Column(Integer, default=0)
    open_issues_count = Column(Integer, default=0)
    watchers_count = Column(Integer, default=0)
    readme_size = Column(Integer, default=0)
    has_license = Column(Boolean, default=False)
    license_name = Column(String(150))
    topics = Column(JSON)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
    pushed_at = Column(DateTime)
    user = relationship('User', back_populates='repositories')