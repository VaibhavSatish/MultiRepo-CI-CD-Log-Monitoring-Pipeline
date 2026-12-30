import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON, ForeignKey, Boolean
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

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()