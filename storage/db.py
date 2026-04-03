import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

# Create data directory if it doesn't exist
os.makedirs("data", exist_ok=True)

# Use SQLite as default if DB_URL not set
DB_URL = os.getenv("DB_URL", "sqlite:///data/arbitrage.db")

engine = create_engine(DB_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)

def get_session():
    """Get database session"""
    return SessionLocal()