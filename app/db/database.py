from sqlalchemy import create_engine, pool, text
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import OperationalError
import time
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

# Database connection with retries for Kubernetes readiness
def create_db_engine():
    """Create database engine with retry logic."""
    max_retries = 5
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            engine = create_engine(
                settings.DATABASE_URL,
                echo=settings.DEBUG,
                poolclass=pool.NullPool,  # Disable connection pooling for K8s
            )
            # Test connection
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Database connected successfully")
            return engine
        except OperationalError as e:
            retry_count += 1
            logger.warning(f"Database connection attempt {retry_count}/{max_retries} failed: {e}")
            if retry_count < max_retries:
                time.sleep(2 ** retry_count)  # Exponential backoff
            else:
                raise

engine = create_db_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
