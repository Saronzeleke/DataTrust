# backend/tasks.py
from celery import Celery
import os
import logging

# ✅ Initialize logger
logger = logging.getLogger("datatrust.tasks")

# Use the same Redis URL as your config
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Create Celery instance
celery = Celery(
    "datatrust",
    broker=REDIS_URL,
    backend=REDIS_URL
)

# Configure Celery
celery.conf.update(
    task_track_started=True,
    result_expires=3600,
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    broker_connection_retry_on_startup=True,
)

# Import tasks - FIX THE IMPORT PATH based on your structure
try:
    # Try different import paths based on your project structure
    from backend.routes.analyze import process_analysis
    logger.info("✅ Successfully imported process_analysis from backend.routes.analyze")
except ImportError as e:
    logger.error(f"❌ Failed to import process_analysis: {e}")
    # If the above fails, try alternative import paths
    try:
        from routes.analyze import process_analysis
        logger.info("✅ Successfully imported process_analysis from routes.analyze")
    except ImportError as e2:
        logger.error(f"❌ All import attempts failed: {e2}")
        # Don't raise here, let Celery start anyway