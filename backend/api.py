from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import dask.dataframe as dd
import pandas as pd
import io
import logging
import json
from backend.routes.analyze import AdvancedDataAnalyzer
from backend.onchain import PolkadotInterface
from backend.models import FileHash, get_db
from sqlalchemy.orm import Session
from typing import Dict

app = FastAPI(title="DataTrust API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
analyzer = AdvancedDataAnalyzer()
polkadot = PolkadotInterface()
logger = logging.getLogger("datatrust.api")

class AnalysisResponse(BaseModel):
    file_hash: str
    quality_report: Dict
    anomalies: list
    clusters: Dict
    trust_score: float
    grade: str
    tx_hash: str
    block: str
    timestamp: int
    warning: str | None = None

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_dataset(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Analyze uploaded dataset and anchor results on Polkadot."""
    try:
        if not file.filename.endswith(('.csv', '.xlsx')):
            raise HTTPException(status_code=400, detail="Only CSV or Excel files are supported")
        
        content = await file.read()
        try:
            if file.filename.endswith('.csv'):
                pandas_df = pd.read_csv(io.BytesIO(content), dtype_backend='numpy_nullable', low_memory=False)
                data = dd.from_pandas(pandas_df, npartitions=4)
            else:
                data = dd.from_pandas(pd.read_excel(io.BytesIO(content)), npartitions=4)
        except Exception as e:
            logger.error(f"Error reading file {file.filename}: {e}")
            raise HTTPException(status_code=400, detail=f"Failed to read file: {str(e)}")
        
        analysis_result = analyzer.process_analysis(data)
        
        metadata = {
            "trust_score": analysis_result["trust_score"],
            "grade": analysis_result["grade"],
            "analysis_time": analysis_result["analysis_time"]
        }
        anchor_result = polkadot.anchor_dataset(analysis_result["file_hash"], metadata)
        
        db_record = FileHash(
            file_hash=analysis_result["file_hash"],
            analysis_summary=json.dumps(analysis_result, default=str),
            trust_score=analysis_result["trust_score"]
        )
        db.add(db_record)
        db.commit()
        
        response = {
            **analysis_result,
            "tx_hash": anchor_result["tx_hash"],
            "block": anchor_result["block"],
            "timestamp": anchor_result["timestamp"]
        }
        if anchor_result.get("warning"):
            response["warning"] = anchor_result["warning"]
        
        return response
    except Exception as e:
        logger.error(f"Error processing file {file.filename}: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}. Please check file format or Polkadot account balance.")

@app.get("/history/{file_hash}")
async def get_dataset_history(file_hash: str):
    """Retrieve anchoring history for a dataset."""
    try:
        history = polkadot.query_dataset_history(file_hash)
        return JSONResponse(content={"history": history})
    except Exception as e:
        logger.error(f"Error querying history for {file_hash}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/verify/{file_hash}")
async def verify_dataset(file_hash: str, db: Session = Depends(get_db)):
    """Verify dataset integrity by comparing local and on-chain data."""
    try:
        history = polkadot.query_dataset_history(file_hash)
        db_record = db.query(FileHash).filter(FileHash.file_hash == file_hash).first()
        if not db_record or not history:
            raise HTTPException(status_code=404, detail="Dataset not found")
        
        db_summary = json.loads(db_record.analysis_summary, strict=False)
        onchain_metadata = history[-1]["metadata"] if history else {}
        
        is_valid = (
            db_summary["trust_score"] == onchain_metadata.get("trust_score") and
            db_summary["grade"] == onchain_metadata.get("grade")
        )
        return JSONResponse(content={"is_valid": is_valid, "history": history})
    except Exception as e:
        logger.error(f"Error verifying dataset {file_hash}: {e}")
        raise HTTPException(status_code=500, detail=str(e))