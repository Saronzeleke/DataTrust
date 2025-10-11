# backend/main.py
from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from backend.routes import analyze, visualize
from backend.utils import init_db
from backend.config import REDIS_CLIENT  # ✅ Use centralized config
import json
import logging

app = FastAPI(title="DataTrust", version="2.3.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(analyze.router, prefix="/api")
app.include_router(visualize.router, prefix="/api")

logger = logging.getLogger("datatrust")

@app.on_event("startup")
async def startup_event():
    init_db()
    logger.info("DataTrust API started successfully")

@app.websocket("/ws/progress/{task_id}")
async def websocket_progress(websocket: WebSocket, task_id: str):
    await websocket.accept()
    try:
        # ✅ Use centralized Redis client from config
        if REDIS_CLIENT:
            pubsub = REDIS_CLIENT.pubsub()
            pubsub.subscribe(f"progress:{task_id}")
            
            for message in pubsub.listen():
                if message["type"] == "message":
                    await websocket.send_text(message["data"])
        else:
            await websocket.send_text(json.dumps({"error": "Redis not available"}))
    except Exception as e:
        logger.error(f"WebSocket error for task {task_id}: {e}")
        await websocket.send_text(json.dumps({"error": "WebSocket connection failed"}))
    finally:
        try:
            if 'pubsub' in locals():
                pubsub.close()
        except:
            pass

@app.get("/")
async def root():
    return {"message": "DataTrust API", "version": "2.3.0"}

@app.get("/health")
async def health_check():
    from backend.config import check_database_health, check_redis_health
    return {
        "status": "healthy",
        "database": check_database_health(),
        "redis": check_redis_health()
    }
# from fastapi import FastAPI, UploadFile, File
# from fastapi.middleware.cors import CORSMiddleware
# from datetime import datetime
# from hashlib import sha256
# from sqlalchemy.orm import Session
# from backend import models, database
# import os, io, json

# app = FastAPI(title="DataTrust Backend - Python Edition")

# # allow frontend calls
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# models.Base.metadata.create_all(bind=database.engine)

# @app.post("/hash_file/")
# async def hash_file(file: UploadFile = File(...)):
#     contents = await file.read()
#     file_hash = sha256(contents).hexdigest()
#     db = Session(database.engine)
#     record = models.FileHash(
#         filename=file.filename,
#         file_hash=file_hash,
#         created_at=datetime.utcnow()
#     )
#     db.add(record)
#     db.commit()
#     db.refresh(record)
#     db.close()
#     return {"hash": file_hash, "timestamp": record.created_at, "filename": file.filename}

# @app.get("/verify/{file_hash}")
# def verify(file_hash: str):
#     db = Session(database.engine)
#     record = db.query(models.FileHash).filter(models.FileHash.file_hash == file_hash).first()
#     db.close()
#     if record:
#         return {"verified": True, "filename": record.filename, "timestamp": record.created_at}
#     return {"verified": False, "message": "Hash not found."}
#2
# from fastapi import FastAPI, UploadFile, File, BackgroundTasks, Depends, HTTPException, Query
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import JSONResponse, HTMLResponse
# from fastapi.templating import Jinja2Templates
# from fastapi.staticfiles import StaticFiles
# from sqlalchemy.orm import Session
# from sqlalchemy import func, desc, text
# import pandas as pd
# import numpy as np
# import io
# import redis
# from backend import models, database, config
# from backend.utils import AdvancedDataQualityAnalyzer, compute_sha256, compute_metadata_hash
# from backend.database import engine, SessionLocal, get_db
# from substrateinterface import SubstrateInterface, Keypair
# from dotenv import load_dotenv
# from typing import Dict, Any, List, Optional
# import datetime
# import hashlib
# import json
# import logging
# import traceback
# import os
# import time
# from sqlalchemy import exc

# load_dotenv()
# models.Base.metadata.create_all(bind=engine)

# app = FastAPI(
#     title="DataTrust - Polkadot Hackathon",
#     description="Blockchain-verified data quality assessment with ML-powered insights on Polkadot",
#     version="2.2.0",
#     docs_url="/docs",
#     redoc_url="/redoc"
# )

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# app.mount("/static", StaticFiles(directory="static"), name="static")
# templates = Jinja2Templates(directory="templates")

# logger = logging.getLogger("datatrust")
# logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

# # Initialize advanced analyzer with parallel processing
# quality_analyzer = AdvancedDataQualityAnalyzer(n_jobs=-1)

# def safe_serialize(obj):
#     """Safe JSON serializer for numpy types and other non-serializable objects"""
#     if isinstance(obj, (bool, np.bool_)):
#         return bool(obj)
#     elif isinstance(obj, (np.integer, np.int64)):
#         return int(obj)
#     elif isinstance(obj, (np.floating, np.float64)):
#         return float(obj)
#     elif isinstance(obj, (np.ndarray,)):
#         return obj.tolist()
#     elif pd.isna(obj):
#         return None
#     elif hasattr(obj, 'isoformat'):
#         return obj.isoformat()
#     raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")

# def _background_push_and_queue(record_id: int, file_hash: str, metadata_hash: str | None, max_attempts: int = 3):
#     """Background task for blockchain push with retry logic and exponential backoff"""
#     db = SessionLocal()
#     attempts = 0
#     base_delay = config.RETRY_BASE_DELAY
    
#     try:
#         substrate = SubstrateInterface(url=config.SUBSTRATE_RPC_URL)
#         keypair = Keypair.create_from_mnemonic(config.SUBSTRATE_SEED)
#         while attempts < max_attempts:
#             try:
#                 logger.info(f"Background: pushing to chain for record {record_id}, attempt {attempts + 1}")
#                 nonce = substrate.query("System", "Account", [keypair.ss58_address])["nonce"].value
#                 call = substrate.compose_call(
#                     call_module="System",
#                     call_function="remark",
#                     call_params={"remark": f"{file_hash}:{metadata_hash or ''}"}
#                 )
#                 extrinsic = substrate.create_signed_extrinsic(call=call, keypair=keypair, nonce=nonce)
#                 receipt = substrate.submit_extrinsic(extrinsic)
                
#                 rec = db.query(models.FileHash).get(record_id)
#                 if rec:
#                     rec.onchain_tx = receipt['extrinsic_hash']
#                     rec.retry_state = "SUCCESS"
#                     db.add(rec)
#                     db.commit()
#                     logger.info(f"Background: updated DB record {record_id} with tx {receipt['extrinsic_hash']}")
                    
#                     redis_key = f"file_advanced:{file_hash}"
#                     config.REDIS_CLIENT.hset(redis_key, "onchain_tx", receipt['extrinsic_hash'])
#                     return
#             except Exception as e:
#                 attempts += 1
#                 if attempts >= max_attempts:
#                     logger.error(f"Background: max attempts reached for record {record_id}: {str(e)}")
#                     rec = db.query(models.FileHash).get(record_id)
#                     if rec:
#                         rec.retry_state = "FAILED"
#                         db.add(rec)
#                         db.commit()
                    
#                     payload = json.dumps({
#                         "record_id": record_id,
#                         "file_hash": file_hash,
#                         "metadata_hash": metadata_hash,
#                         "attempts": attempts
#                     })
#                     config.REDIS_CLIENT.rpush(config.RETRY_QUEUE_KEY, payload)
#                     logger.info(f"Background: queued record {record_id} for retry")
#                     break
#                 logger.warning(f"Background: attempt {attempts} failed for record {record_id}: {str(e)}")
#                 time.sleep(base_delay * (2 ** attempts))
#     except Exception as e:
#         logger.error(f"Background: unexpected error for record {record_id}: {str(e)}")
#     finally:
#         db.close()

# def retry_worker():
#     """Retry worker for failed blockchain pushes"""
#     db = SessionLocal()
#     base_delay = config.RETRY_BASE_DELAY
    
#     while True:
#         try:
#             payload = config.REDIS_CLIENT.lpop(config.RETRY_QUEUE_KEY)
#             if payload:
#                 data = json.loads(payload)
#                 record_id = data["record_id"]
#                 file_hash = data["file_hash"]
#                 metadata_hash = data["metadata_hash"]
#                 attempts = data.get("attempts", 0)
                
#                 if attempts >= config.RETRY_MAX_ATTEMPTS:
#                     logger.error(f"Retry worker: max attempts reached for record {record_id}")
#                     continue
                
#                 logger.info(f"Retry worker: processing record {record_id}, attempt {attempts + 1}")
#                 _background_push_and_queue(record_id, file_hash, metadata_hash, max_attempts=1)
#             time.sleep(base_delay)
#         except Exception as e:
#             logger.error(f"Retry worker failed: {str(e)}")
#             time.sleep(base_delay)
#         finally:
#             db.close()

# @app.on_event("startup")
# async def startup_event():
#     """Start retry worker in background"""
#     import threading
#     threading.Thread(target=retry_worker, daemon=True).start()
#     logger.info("Retry worker started")

# @app.get("/", response_class=HTMLResponse)
# async def root(request):
#     """Serve main UI page"""
#     return templates.TemplateResponse("index.html", {"request": request})

# @app.get("/health")
# async def health():
#     """Enhanced health check with system status"""
#     redis_status = "healthy"
#     try:
#         if config.REDIS_CLIENT:
#             config.REDIS_CLIENT.ping()
#         else:
#             redis_status = "unhealthy"
#     except:
#         redis_status = "unhealthy"
    
#     db_status = "healthy"
#     try:
#         db = SessionLocal()
#         db.execute(text("SELECT 1"))
#         db.close()
#     except Exception as e:
#         logger.error(f"Database health check failed: {e}")
#         db_status = "unhealthy"
    
#     blockchain_status = "healthy"
#     try:
#         substrate = SubstrateInterface(url=config.SUBSTRATE_RPC_URL)
#         substrate.get_block_number(None)
#     except:
#         blockchain_status = "unhealthy"
    
#     return {
#         "status": "ok",
#         "time": str(datetime.datetime.utcnow()),
#         "services": {
#             "redis": redis_status,
#             "database": db_status,
#             "polkadot": blockchain_status
#         },
#         "version": "2.2.0"
#     }

# @app.post("/analyze_advanced/")
# async def analyze_advanced(
#     background_tasks: BackgroundTasks,
#     file: UploadFile = File(...),
#     db: Session = Depends(get_db)
# ):
#     allowed_extensions = {'.csv', '.tsv', '.txt', '.tab', '.json', '.jsonl', '.xlsx', '.xls'}
#     file_ext = os.path.splitext(file.filename.lower())[1]
    
#     if file_ext not in allowed_extensions:
#         raise HTTPException(status_code=400, detail=f"File type not supported. Allowed: {', '.join(allowed_extensions)}")
    
#     contents = await file.read()
#     if len(contents) > config.MAX_FILE_SIZE:
#         raise HTTPException(status_code=400, detail=f"File too large (max {config.MAX_FILE_SIZE // (1024 * 1024)}MB)")
    
#     if not contents:
#         raise HTTPException(status_code=400, detail="Empty file")
    
#     file_hash = compute_sha256(contents)
#     existing_record = db.query(models.FileHash).filter(models.FileHash.file_hash == file_hash).first()
#     if existing_record:
#         redis_key = f"file_advanced:{file_hash}"
#         cached = config.REDIS_CLIENT.hgetall(redis_key)
#         if cached and cached.get("analysis"):
#             return {
#                 "status": "cached",
#                 "file_hash": file_hash,
#                 "trust_score": float(cached.get("trust_score", 0)),
#                 "quality_grade": cached.get("quality_grade"),
#                 "data_category": cached.get("data_category"),
#                 "advanced_analysis": json.loads(cached.get("analysis", "{}")),
#                 "cached_at": cached.get("cached_at"),
#                 "onchain_tx": cached.get("onchain_tx"),
#                 "record_id": existing_record.id,
#                 "visualizations": json.loads(cached.get("analysis", "{}")).get("visualizations", {})
#             }
    
#     try:
#         analysis_results = quality_analyzer.compute_comprehensive_signals(contents, file.filename)
#         if "error" in analysis_results:
#             raise HTTPException(status_code=400, detail=f"Analysis failed: {analysis_results['error']}")
        
#         def convert_numpy_types(value):
#             if isinstance(value, (np.integer, np.int64)):
#                 return int(value)
#             elif isinstance(value, (np.floating, np.float64)):
#                 return float(value)
#             elif isinstance(value, (np.bool_)):
#                 return bool(value)
#             elif isinstance(value, (np.ndarray)):
#                 return value.tolist()
#             return value

#         trust_score = convert_numpy_types(analysis_results.get("trust_score", 0))
#         quality_grade = convert_numpy_types(analysis_results.get("quality_grade", "F"))
#         data_category = convert_numpy_types(analysis_results.get("data_category", "general"))
#         metadata_hash = compute_metadata_hash(analysis_results)
        
#         analysis_summary_data = {
#             "trust_score": trust_score,
#             "quality_grade": quality_grade,
#             "row_count": convert_numpy_types(analysis_results.get("basic_stats", {}).get("row_count", 0)),
#             "column_count": convert_numpy_types(analysis_results.get("basic_stats", {}).get("column_count", 0)),
#             "anomaly_score": convert_numpy_types(analysis_results.get("anomaly_detection", {}).get("anomaly_score", 0)),
#             "data_category": data_category,
#             "file_format": convert_numpy_types(analysis_results.get("file_info", {}).get("format", "unknown"))
#         }
        
#         record = models.FileHash(
#             filename=file.filename,
#             file_hash=file_hash,
#             metadata_hash=metadata_hash,
#             onchain_tx=None,
#             retry_state="PENDING",
#             trust_score=trust_score,
#             quality_grade=quality_grade,
#             analysis_summary=json.dumps(analysis_summary_data, default=safe_serialize),
#             file_size_kb=convert_numpy_types(len(contents) // 1024),
#             data_category=data_category
#         )
        
#         db.add(record)
#         try:
#             db.commit()
#             db.refresh(record)
#         except exc.IntegrityError as e:
#             db.rollback()
#             logger.error(f"Database integrity error: {e}")
#             raise HTTPException(status_code=400, detail="Data integrity violation - possible duplicate file hash")
#         except exc.SQLAlchemyError as e:
#             db.rollback()
#             logger.error(f"Database error: {e}")
#             raise HTTPException(status_code=500, detail="Database operation failed")
        
#         try:
#             redis_key = f"file_advanced:{file_hash}"
#             config.REDIS_CLIENT.hset(redis_key, mapping={
#                 "analysis": json.dumps(analysis_results, default=safe_serialize),
#                 "trust_score": str(trust_score),
#                 "quality_grade": quality_grade,
#                 "data_category": data_category,
#                 "metadata_hash": metadata_hash,
#                 "onchain_tx": "",
#                 "cached_at": str(datetime.datetime.utcnow())
#             })
#             config.REDIS_CLIENT.expire(redis_key, 3600)
#         except Exception as e:
#             logger.warning(f"Redis caching failed: {e}")
        
#         background_tasks.add_task(_background_push_and_queue, record.id, file_hash, metadata_hash)
        
#         return {
#             "status": "analyzed",
#             "file_hash": file_hash,
#             "trust_score": trust_score,
#             "quality_grade": quality_grade,
#             "data_category": data_category,
#             "file_format": analysis_results.get("file_info", {}).get("format", "unknown"),
#             "advanced_analysis": analysis_results,
#             "record_id": record.id,
#             "visualizations": analysis_results.get("visualizations", {}),
#             "message": f"Advanced analysis complete. {file.filename} processed as {analysis_results.get('file_info', {}).get('format', 'unknown')} format."
#         }
        
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Advanced analysis failed: {str(e)}")
#         logger.error(traceback.format_exc())
#         raise HTTPException(status_code=500, detail="Analysis failed due to internal error")

# @app.get("/visualization/{file_hash}/{viz_type}", response_class=HTMLResponse)
# async def get_visualization(file_hash: str, viz_type: str, db: Session = Depends(get_db)):
#     """Display visualization for a given file hash"""
#     record = db.query(models.FileHash).filter(models.FileHash.file_hash == file_hash).first()
#     if not record:
#         return "<h1>Error: File not found</h1>"
    
#     try:
#         redis_key = f"file_advanced:{file_hash}"
#         cached = config.REDIS_CLIENT.hgetall(redis_key)
#         if cached and cached.get("analysis"):
#             analysis = json.loads(cached.get("analysis"))
#         else:
#             raise HTTPException(status_code=404, detail="Analysis not found in cache and no file content available")
        
#         viz_data = analysis.get("visualizations", {}).get(viz_type)
#         if not viz_data:
#             return f"<h1>Error: Visualization {viz_type} not available</h1>"
        
#         return f"""
#         <html>
#             <head>
#                 <title>DataTrust Visualization</title>
#                 <style>
#                     body {{ font-family: Arial, sans-serif; margin: 20px; }}
#                     h1 {{ color: #2c3e50; }}
#                     img {{ max-width: 100%; }}
#                 </style>
#             </head>
#             <body>
#                 <h1>{viz_type.replace('_', ' ').title()} for {record.filename}</h1>
#                 <img src="data:image/png;base64,{viz_data}" alt="{viz_type}">
#                 <p><a href="/">Back to Home</a></p>
#             </body>
#         </html>
#         """
#     except Exception as e:
#         logger.error(f"Visualization failed: {str(e)}")
#         return f"<h1>Error: Failed to generate visualization - {str(e)}</h1>"

# @app.get("/dataset_health/{file_hash}")
# async def dataset_health(file_hash: str, db: Session = Depends(get_db)):
#     """Comprehensive dataset health report"""
#     record = db.query(models.FileHash).filter(models.FileHash.file_hash == file_hash).first()
#     if not record:
#         return JSONResponse(status_code=404, content={"error": "Dataset not found"})
    
#     redis_key = f"file_advanced:{file_hash}"
#     cached = config.REDIS_CLIENT.hgetall(redis_key)
    
#     analysis = {}
#     if cached and cached.get("analysis"):
#         analysis = json.loads(cached.get("analysis"))
#     elif record.analysis_summary:
#         analysis = json.loads(record.analysis_summary)
    
#     health_report = _generate_health_report(analysis)
#     recommendations = _generate_recommendations(analysis)
    
#     return {
#         "file_hash": file_hash,
#         "filename": record.filename,
#         "trust_score": record.trust_score,
#         "quality_grade": record.quality_grade,
#         "data_category": record.data_category,
#         "onchain_verified": bool(record.onchain_tx),
#         "blockchain_tx": record.onchain_tx,
#         "health_report": health_report,
#         "recommendations": recommendations,
#         "analysis_timestamp": record.created_at.isoformat() if record.created_at else None,
#         "visualizations": analysis.get("visualizations", {})
#     }

# @app.get("/quality_benchmark/")
# async def quality_benchmark(db: Session = Depends(get_db)):
#     """Benchmark current dataset against all uploaded datasets"""
#     try:
#         records = db.query(models.FileHash).filter(models.FileHash.trust_score.isnot(None)).all()
        
#         if not records:
#             return {
#                 "message": "No benchmark data available",
#                 "total_datasets": 0
#             }
        
#         trust_scores = [rec.trust_score for rec in records if rec.trust_score is not None]
        
#         quality_distribution = {
#             "A+": len([s for s in trust_scores if s >= 90]),
#             "A": len([s for s in trust_scores if 80 <= s < 90]),
#             "B": len([s for s in trust_scores if 70 <= s < 80]),
#             "C": len([s for s in trust_scores if 60 <= s < 70]),
#             "D": len([s for s in trust_scores if 50 <= s < 60]),
#             "F": len([s for s in trust_scores if s < 50])
#         }
        
#         return {
#             "benchmark_stats": {
#                 "total_datasets": len(trust_scores),
#                 "average_trust_score": round(np.mean(trust_scores), 2),
#                 "median_trust_score": round(np.median(trust_scores), 2),
#                 "std_dev_trust_score": round(np.std(trust_scores), 2),
#                 "top_10_percentile": round(np.percentile(trust_scores, 90), 2),
#                 "bottom_10_percentile": round(np.percentile(trust_scores, 10), 2),
#             },
#             "quality_distribution": quality_distribution,
#             "performance_insights": _generate_performance_insights(trust_scores)
#         }
#     except Exception as e:
#         logger.error(f"Benchmark calculation failed: {str(e)}")
#         raise HTTPException(status_code=500, detail="Benchmark calculation failed")

# @app.get("/verify/{file_hash}")
# async def verify(file_hash: str, db: Session = Depends(get_db)):
#     """Enhanced verification with quality context"""
#     record = db.query(models.FileHash).filter(models.FileHash.file_hash == file_hash).first()
#     if not record:
#         return {"verified": False, "message": "Hash not found in database"}
    
#     verification_result = {
#         "verified": True,
#         "filename": record.filename,
#         "timestamp": record.created_at.isoformat() if record.created_at else None,
#         "onchain_tx": record.onchain_tx,
#         "metadata_hash": record.metadata_hash,
#         "retry_state": record.retry_state,
#         "trust_score": record.trust_score,
#         "quality_grade": record.quality_grade,
#         "data_category": record.data_category,
#         "blockchain_verified": bool(record.onchain_tx)
#     }
    
#     if record.trust_score:
#         if record.trust_score >= 80:
#             verification_result["quality_assessment"] = "High Quality"
#         elif record.trust_score >= 60:
#             verification_result["quality_assessment"] = "Moderate Quality"
#         else:
#             verification_result["quality_assessment"] = "Needs Review"
    
#     return verification_result

# @app.get("/recent_analyses/")
# async def recent_analyses(
#     limit: int = Query(10, ge=1, le=100),
#     db: Session = Depends(get_db)
# ):
#     """Get recent data quality analyses"""
#     records = db.query(models.FileHash)\
#         .filter(models.FileHash.trust_score.isnot(None))\
#         .order_by(desc(models.FileHash.created_at))\
#         .limit(limit)\
#         .all()
    
#     return {
#         "recent_analyses": [
#             {
#                 "filename": rec.filename,
#                 "file_hash": rec.file_hash,
#                 "trust_score": rec.trust_score,
#                 "quality_grade": rec.quality_grade,
#                 "data_category": rec.data_category,
#                 "timestamp": rec.created_at.isoformat() if rec.created_at else None,
#                 "onchain_verified": bool(rec.onchain_tx),
#                 "row_count": json.loads(rec.analysis_summary).get("row_count", 0) if rec.analysis_summary else 0,
#                 "visualizations": json.loads(rec.analysis_summary).get("visualizations", {}) if rec.analysis_summary else {}
#             }
#             for rec in records
#         ],
#         "total_returned": len(records)
#     }

# @app.get("/data_categories/")
# async def data_categories(db: Session = Depends(get_db)):
#     """Get statistics by data categories"""
#     records = db.query(models.FileHash).filter(models.FileHash.data_category.isnot(None)).all()
    
#     categories = {}
#     for rec in records:
#         if rec.data_category:
#             if rec.data_category not in categories:
#                 categories[rec.data_category] = []
#             categories[rec.data_category].append(rec.trust_score or 0)
    
#     category_stats = {}
#     for category, scores in categories.items():
#         category_stats[category] = {
#             "count": len(scores),
#             "average_trust_score": round(np.mean(scores), 2),
#             "max_trust_score": round(max(scores), 2),
#             "min_trust_score": round(min(scores), 2)
#         }
    
#     return {
#         "categories": category_stats,
#         "total_categorized": sum(len(scores) for scores in categories.values())
#     }

# def _generate_health_report(analysis: Dict) -> Dict[str, Any]:
#     """Generate human-readable health report"""
#     trust_score = analysis.get("trust_score", 0)
#     basic_stats = analysis.get("basic_stats", {})
#     data_quality = analysis.get("data_quality", {})
#     anomaly_detection = analysis.get("anomaly_detection", {})
    
#     if trust_score >= 80:
#         overall_health = "Excellent"
#         health_color = "green"
#     elif trust_score >= 60:
#         overall_health = "Good"
#         health_color = "blue"
#     elif trust_score >= 40:
#         overall_health = "Fair"
#         health_color = "orange"
#     else:
#         overall_health = "Poor"
#         health_color = "red"
    
#     return {
#         "overall_health": overall_health,
#         "health_color": health_color,
#         "trust_score": trust_score,
#         "trust_score_breakdown": analysis.get("trust_score_breakdown", {}),
#         "key_metrics": {
#             "completeness": data_quality.get("completeness_score", 0),
#             "anomaly_free": 100 - anomaly_detection.get("anomaly_score", 0),
#             "consistency": data_quality.get("schema_consistency", {}).get("score", 0),
#             "freshness": analysis.get("temporal_analysis", {}).get("freshness_score", 0),
#             "provenance": analysis.get("provenance_score", 0)
#         },
#         "dataset_size": {
#             "rows": basic_stats.get("row_count", 0),
#             "columns": basic_stats.get("column_count", 0),
#             "memory_mb": basic_stats.get("memory_usage_mb", 0)
#         }
#     }

# def _generate_recommendations(analysis: Dict) -> List[str]:
#     """Generate data quality improvement recommendations"""
#     recommendations = []
#     trust_score = analysis.get("trust_score", 0)
#     data_quality = analysis.get("data_quality", {})
#     anomaly_detection = analysis.get("anomaly_detection", {})
#     breakdown = analysis.get("trust_score_breakdown", {})
    
#     if trust_score < 60:
#         recommendations.append("Implement comprehensive data cleaning and validation processes")
    
#     if data_quality.get("null_percentage", 0) > 20:
#         recommendations.append("High null percentage detected. Use imputation techniques or improve data collection")
    
#     if anomaly_detection.get("anomaly_score", 0) > 15:
#         recommendations.append("Significant anomalies detected. Investigate outliers and data entry errors")
    
#     if data_quality.get("duplicate_percentage", 0) > 10:
#         recommendations.append("Duplicate records found. Apply deduplication to improve data quality")
    
#     if breakdown.get("provenance", 100) < 80:
#         recommendations.append("Add source metadata or structured filenames to improve data provenance")
    
#     completeness = data_quality.get("completeness_score", 0)
#     if completeness < 80:
#         recommendations.append(f"Data completeness is {completeness}%. Target at least 95% completeness")
    
#     if not recommendations and trust_score >= 80:
#         recommendations.append("Data quality is excellent. Continue current data management practices")
    
#     return recommendations

# def _generate_performance_insights(trust_scores: List[float]) -> Dict[str, Any]:
#     """Generate performance insights from trust scores"""
#     if not trust_scores:
#         return {}
    
#     avg_score = np.mean(trust_scores)
    
#     if avg_score >= 75:
#         trend = "positive"
#         insight = "Your datasets consistently meet high quality standards"
#     elif avg_score >= 60:
#         trend = "stable"
#         insight = "Dataset quality is acceptable but could benefit from targeted improvements"
#     else:
#         trend = "needs_attention"
#         insight = "Initiate data quality improvement strategies to enhance trust scores"
    
#     return {
#         "trend": trend,
#         "insight": insight,
#         "recommendation": "Maintain regular data quality monitoring and blockchain verification"
#     }

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="localhost", port=8000)