import logging
import os
import random
import time
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database connection string from environment variable
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/appdb")

# SQLAlchemy Engine
# For a production application, you'd want a robust connection pool.
# For this demo, we'll keep it simple.
engine = create_engine(DATABASE_URL, pool_size=5, max_overflow=10) # Using a connection pool

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def init_db():
    # This would typically be handled by a migration tool like Alembic
    Base.metadata.create_all(bind=engine)
    logger.info("Database initialized.")

@contextmanager
def get_db():
    """Dependency for getting a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_db_connection():
    """
    Returns a database connection from the pool.
    """
    db = SessionLocal()
    return db

def close_db_connection(db):
    """Closes the database connection."""
    db.close()

def demonstrate_db_operations():
    """Demonstrates basic database operations."""
    try:
        with get_db() as db:
            # Perform some dummy operations
            logger.info(f"Performing DB operations with session: {db}")
            time.sleep(0.1) # Simulate some work
        logger.info("DB operations completed and session closed.")
    except Exception as e:
        logger.error(f"Error during DB operations: {e}")

# This part is for direct execution if needed, not typically used in a web app context
if __name__ == "__main__":
    init_db()
    for _ in range(10):
        demonstrate_db_operations()
        time.sleep(0.5)
