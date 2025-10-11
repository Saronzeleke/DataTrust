from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import datetime
import logging
import threading
from backend import config, database
from backend.routes import analyze, visualize
from backend.utils import retry_worker

app = FastAPI(
    title="DataTrust - Polkadot Hackathon",
    description="Blockchain-verified data quality assessment with ML-powered insights on Polkadot",
    version="2.2.1",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Logging configuration
logger = logging.getLogger("datatrust")
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

# Include routers
app.include_router(analyze.router, prefix="/api")
app.include_router(visualize.router, prefix="/api")

@app.on_event("startup")
async def startup_event():
    """Start retry worker in background"""
    threading.Thread(target=retry_worker, daemon=True).start()
    logger.info("Retry worker started")

@app.get("/", response_class=HTMLResponse)
async def root(request):
    """Serve main UI page"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/health")
async def health(db: Session = Depends(database.get_db)):
    """Enhanced health check with system status"""
    redis_status = "healthy"
    try:
        if config.REDIS_CLIENT:
            config.REDIS_CLIENT.ping()
        else:
            redis_status = "unhealthy"
    except:
        redis_status = "unhealthy"

    db_status = "healthy"
    try:
        db.execute(text("SELECT 1"))
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "unhealthy"

    blockchain_status = "healthy"
    try:
        from backend.onchain import PolkadotInterface
        substrate = PolkadotInterface().substrate
        substrate.get_block_number(None)
    except:
        blockchain_status = "unhealthy"

    return {
        "status": "ok",
        "time": str(datetime.utcnow()),
        "services": {
            "redis": redis_status,
            "database": db_status,
            "polkadot": blockchain_status
        },
        "version": "2.2.1"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)