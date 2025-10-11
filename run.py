#!/usr/bin/env python3
import subprocess
import sys
import time
import threading
from backend.database import engine, Base
from backend import models
import test_redis
import os
def start_redis():
    """Check if Redis is running"""
    try:
        
        r = test_redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis is running")
        return True
    except:
        print("❌ Redis is not running. Please start Redis:")
        print("  Ubuntu: sudo systemctl start redis")
        print("  macOS: brew services start redis")
        print("  Windows: start Redis server manually")
        return False

def setup_database():
    """Create database tables"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created")
        return True
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

def start_retry_worker():
    """Start the retry worker in a separate thread"""
    def run_worker():
        try:
            from backend.retry_worker import run_loop
            run_loop()
        except Exception as e:
            print(f"❌ Retry worker failed: {e}")
    
    worker_thread = threading.Thread(target=run_worker, daemon=True)
    worker_thread.start()
    print("✅ Retry worker started")
    return worker_thread

def main():
    print("🚀 Starting DataTrust Pro...")
    
    # Check Redis
    if not start_redis():
        sys.exit(1)
    
    # Setup database
    if not setup_database():
        sys.exit(1)
    
    # Start retry worker
    worker_thread = start_retry_worker()
    
    # Start FastAPI server
    print("🌐 Starting FastAPI server on http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("\nPress Ctrl+C to stop the server")
    
    try:
        subprocess.run([sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "localhost", "--port", "8000", "--reload"])
    except KeyboardInterrupt:
        print("\n🛑 Server stopped")
    except Exception as e:
        print(f"❌ Server error: {e}")

if __name__ == "__main__":
    main()