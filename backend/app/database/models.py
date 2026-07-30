from sqlalchemy import Column, String, Integer, DateTime, Text, JSON
from datetime import datetime
from app.database.postgres import Base

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=True)
    email = Column(String, nullable=True)
    password = Column(String, nullable=True)  # Store hashed password
    avatar = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Paper(Base):
    __tablename__ = "papers"
    paper_id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=True)
    authors = Column(JSON, nullable=True)  # List of author strings
    pdf_path = Column(String, nullable=True)
    status = Column(String, default="processing")
    relevance_score = Column(Integer, nullable=True)
    processing_status = Column(String, default="pending")
    state = Column(JSON, nullable=True)  # Serialized workflow state dictionary
    created_at = Column(DateTime, default=datetime.utcnow)

class Note(Base):
    __tablename__ = "notes"
    note_id = Column(String, primary_key=True, index=True)
    user_id = Column(String, nullable=True)
    paper_id = Column(String, nullable=True)
    section_id = Column(String, nullable=True)
    content = Column(Text, nullable=True)
    markdown = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Highlight(Base):
    __tablename__ = "highlights"
    highlight_id = Column(String, primary_key=True, index=True)
    paper_id = Column(String, nullable=True)
    page = Column(Integer, nullable=True)
    text = Column(Text, nullable=True)
    color = Column(String, nullable=True)
    note_id = Column(String, nullable=True)

class Bookmark(Base):
    __tablename__ = "bookmarks"
    bookmark_id = Column(String, primary_key=True, index=True)
    paper_id = Column(String, nullable=True)
    page = Column(Integer, nullable=True)
    label = Column(String, nullable=True)

class ReadingSession(Base):
    __tablename__ = "reading_sessions"
    session_id = Column(String, primary_key=True, index=True)
    user_id = Column(String, nullable=True)
    paper_id = Column(String, nullable=True)
    started = Column(DateTime, default=datetime.utcnow)
    ended = Column(DateTime, nullable=True)
    duration = Column(Integer, nullable=True)
    completion = Column(Integer, nullable=True)

class Project(Base):
    __tablename__ = "projects"
    project_id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    papers = Column(JSON, nullable=True)  # List of paper IDs
    created_at = Column(DateTime, default=datetime.utcnow)

class Conversation(Base):
    __tablename__ = "conversations"
    conversation_id = Column(String, primary_key=True, index=True)
    paper_id = Column(String, nullable=True)
    messages = Column(JSON, nullable=True)  # List of message dictionaries
    created = Column(DateTime, default=datetime.utcnow)
    updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AnalyticsCache(Base):
    __tablename__ = "analytics_cache"
    key = Column(String, primary_key=True, index=True)
    value = Column(JSON, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
