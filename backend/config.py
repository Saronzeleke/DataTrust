# backend/config.py
import os
import redis
import logging
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# ✅ Initialize logger FIRST - this was the main issue!
logger = logging.getLogger("datatrust.config")

# Load environment variables
load_dotenv()

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://datatrust_app:012345678@localhost:5432/datatrust")

try:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()
    logger.info("Database engine initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize database engine: {e}")
    raise

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Redis configuration - using your .env variables
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB = int(os.getenv("REDIS_DB", 0))

# Initialize Redis client with proper error handling
REDIS_CLIENT = None
try:
    REDIS_CLIENT = redis.Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        db=REDIS_DB,
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
        retry_on_timeout=True,
        health_check_interval=30
    )
    # Test the connection
    REDIS_CLIENT.ping()
    logger.info(f"✅ Redis connection established to {REDIS_HOST}:{REDIS_PORT}")
except Exception as e:
    logger.error(f"❌ Redis connection failed: {e}")
    REDIS_CLIENT = None

# Polkadot configuration
POLKADOT_NODE_URL = os.getenv("SUBSTRATE_RPC_URL", "wss://westend-rpc.polkadot.io")
SUBSTRATE_SEED = os.getenv("SUBSTRATE_SEED", "//Alice")  # Fallback for development

# Application settings
APP_NAME = os.getenv("APP_NAME", "DataTrust")
APP_VERSION = os.getenv("APP_VERSION", "2.3.0")
DEBUG_MODE = os.getenv("DEBUG_MODE", "True").lower() in ["true", "1", "yes"]
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", 1024))
MAX_FILE_SIZE = MAX_FILE_SIZE_MB * 1024 * 1024  # Convert to bytes
RETRY_MAX_ATTEMPTS = int(os.getenv("RETRY_MAX_ATTEMPTS", 5))
RETRY_BASE_DELAY_SECONDS = int(os.getenv("RETRY_BASE_DELAY_SECONDS", 60))

# Celery configuration
CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = REDIS_URL

def check_redis_health():
    """Check Redis connection health."""
    if not REDIS_CLIENT:
        return "unavailable"
    try:
        REDIS_CLIENT.ping()
        return "healthy"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        return f"unhealthy: {str(e)}"

def check_database_health():
    """Check database connection health."""
    from sqlalchemy import text
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return f"unhealthy: {str(e)}"

def check_polkadot_health():
    """Check Polkadot node health."""
    try:
        from substrateinterface import SubstrateInterface
        substrate = SubstrateInterface(url=POLKADOT_NODE_URL)
        substrate.get_block_number(None)
        return "healthy"
    except Exception as e:
        logger.error(f"Polkadot health check failed: {e}")
        return f"unhealthy: {str(e)}"

# System-wide configuration validation
def validate_config():
    """Validate all configuration settings on startup."""
    config_issues = []
    
    if not DATABASE_URL:
        config_issues.append("DATABASE_URL is not set")
    
    if not REDIS_URL:
        config_issues.append("REDIS_URL is not set")
    
    if not POLKADOT_NODE_URL:
        config_issues.append("SUBSTRATE_RPC_URL is not set")
    
    if not SUBSTRATE_SEED:
        config_issues.append("SUBSTRATE_SEED is not set")
    
    if MAX_FILE_SIZE_MB <= 0:
        config_issues.append("MAX_FILE_SIZE_MB must be positive")
    
    if config_issues:
        logger.warning(f"Configuration issues detected: {config_issues}")
        return False
    
    logger.info("✅ All configuration settings validated successfully")
    return True

# Validate configuration on import
validate_config()

# Export commonly used constants
__all__ = [
    'DATABASE_URL',
    'REDIS_URL', 
    'REDIS_CLIENT',
    'POLKADOT_NODE_URL',
    'SUBSTRATE_SEED',
    'APP_NAME',
    'APP_VERSION',
    'MAX_FILE_SIZE',
    'RETRY_MAX_ATTEMPTS',
    'RETRY_BASE_DELAY_SECONDS',
    'engine',
    'SessionLocal', 
    'Base',
    'get_db',
    'check_redis_health',
    'check_database_health',
    'check_polkadot_health'
]