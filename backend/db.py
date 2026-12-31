import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON, ForeignKey, Boolean, Text
from sqlalchemy.orm import declarative_base, sessionmaker

DB_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2:://repopulse:repopulse_dev@db:5432/repopulse")
engine = create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Repo(Base):
    __tablename__ = "repos"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    github_url = Column(String, default="")
    branch = Column(String, default="main")
    ahead_count = Column(Integer, default=0)
    behind_count = Column(Integer, default=0)
    uncommitted_files = Column(Integer, default=0)
    dirty_files = Column(JSON, default=list)
    last_synced_at = Column(DateTime, default=datetime.utcnow)
    is_cloned = Column(Boolean, default=False)

class JobRun(Base):
    __tablename__ = "job_runs"

    id = Column(Integer, primary_key=True, index=True)
    repo_name = Column(String, index=True, nullable=False)
    commit_sha = Column(String, nullable=False)
    branch = Column(String, nullable=False)
    status = Column(String, default="queued")  # queued | running | success | failed
    logs = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()