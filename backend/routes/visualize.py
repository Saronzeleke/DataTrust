from fastapi import APIRouter, Response, HTTPException, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import FileHash
from backend.config import REDIS_CLIENT
import plotly.express as px
import plotly.io as pio
import plotly.graph_objects as go
import pandas as pd
import json
import re
import logging
from plotly.subplots import make_subplots
import uuid

router = APIRouter()
logger = logging.getLogger("datatrust.visualize")

def validate_file_hash(file_hash: str) -> str:
    clean_hash = file_hash.replace('"', '').strip()
    if re.match(r'^[a-fA-F0-9]{64}$', clean_hash):
        return clean_hash
    try:
        uuid.UUID(clean_hash)
        return clean_hash
    except ValueError:
        logger.error(f"Invalid file hash format: {clean_hash}")
        raise HTTPException(status_code=400, detail="Invalid file hash format. Must be SHA256 hash or UUID.")

def get_record_by_hash_or_task(db: Session, file_hash: str):
    record = db.query(FileHash).filter(FileHash.file_hash == file_hash).first()
    if record:
        return record
    records = db.query(FileHash).all()
    for rec in records:
        try:
            summary = json.loads(rec.analysis_summary or '{}', strict=False)
            if summary.get('task_id') == file_hash:
                return rec
        except:
            continue
    return None

def cache_visualization(file_hash: str, vis_type: str, data: str):
    if REDIS_CLIENT:
        try:
            key = f"vis:{file_hash}:{vis_type}"
            REDIS_CLIENT.setex(key, 3600, data)
            logger.info(f"Cached visualization {vis_type} for hash {file_hash}")
            return True
        except Exception as e:
            logger.warning(f"Failed to cache visualization: {e}")
            return False
    return False

def get_cached_visualization(file_hash: str, vis_type: str) -> str:
    if REDIS_CLIENT:
        try:
            key = f"vis:{file_hash}:{vis_type}"
            data = REDIS_CLIENT.get(key)
            if data:
                logger.info(f"CACHE HIT - Retrieved visualization {vis_type} for hash {file_hash}")
                return data.decode('utf-8') if isinstance(data, bytes) else data
        except Exception as e:
            logger.warning(f"Failed to retrieve cached visualization: {e}")
    return None

def export_visualization(fig, export_format: str = "png") -> bytes:
    if export_format == "png":
        return pio.to_image(fig, format="png", width=1200, height=800)
    elif export_format == "json":
        return pio.to_json(fig).encode('utf-8')
    else:
        raise ValueError("Unsupported export format")

def generate_recommendations(metrics: dict) -> list:
    recommendations = []
    quality_report = metrics.get("quality_report", {})
    missing_values = quality_report.get("missing_values", {})
    unique_counts = quality_report.get("unique_counts", {})
    missing_percent = sum(missing_values.values()) / sum(unique_counts.values()) * 100 if unique_counts else 0
    if missing_percent > 10:
        recommendations.append("High missing data detected. Consider imputing missing values using mean/median or advanced techniques like KNN.")
    if quality_report.get("duplicates", 0) > 0:
        recommendations.append(f"Found {quality_report['duplicates']} duplicate rows. Remove duplicates to improve data quality.")
    if len(metrics.get("anomalies", [])) > 0:
        recommendations.append(f"Detected {len(metrics['anomalies'])} anomalies. Investigate and consider robust scaling or removal.")
    if metrics.get("clusters", {}).get("n_clusters", 0) == 0:
        recommendations.append("No meaningful clusters found. Adjust DBSCAN parameters or preprocess data to improve clustering.")
    if not recommendations:
        recommendations.append("Dataset quality is high. Monitor for future changes.")
    return recommendations

@router.get("/visualization/{file_hash}/missing")
async def visualization_missing(file_hash: str, export: str = None, db: Session = Depends(get_db)):
    file_hash = validate_file_hash(file_hash)
    cached = get_cached_visualization(file_hash, "missing")
    if cached and not export:
        return Response(content=cached, media_type="application/json")

    rec = get_record_by_hash_or_task(db, file_hash)
    if not rec:
        logger.error(f"Record not found for hash: {file_hash}")
        raise HTTPException(status_code=404, detail="Record not found")

    try:
        analysis_summary = json.loads(rec.analysis_summary or '{}', strict=False)
        quality_report = analysis_summary.get("quality_report", {})
        missing_percent = sum(quality_report.get("missing_values", {}).values()) / sum(quality_report.get("unique_counts", {}).values()) * 100 if quality_report.get("unique_counts", {}) else 0
    except json.JSONDecodeError:
        logger.error(f"Invalid analysis_summary for hash: {file_hash}")
        missing_percent = 0.0

    data = {"Missing": missing_percent, "Present": max(0.0, 100 - missing_percent)}
    df = pd.DataFrame(list(data.items()), columns=["Status", "Count"])
    fig = px.pie(
        df,
        names="Status",
        values="Count",
        title=f"Missing vs Present Data (Hash: {file_hash[:8]}...)",
        color_discrete_sequence=["#FF6B6B", "#4ECDC4"]
    )
    fig.update_layout(margin=dict(t=50, b=50, l=50, r=50))
    
    if export in ["png", "json"]:
        export_data = export_visualization(fig, export)
        return Response(
            content=export_data,
            media_type="image/png" if export == "png" else "application/json",
            headers={"Content-Disposition": f"attachment; filename=missing_{file_hash}.{export}"}
        )

    plot_json = pio.to_json(fig)
    cache_visualization(file_hash, "missing", plot_json)
    return Response(content=plot_json, media_type="application/json")

@router.get("/visualization/{file_hash}/columns")
async def visualization_columns(file_hash: str, export: str = None, db: Session = Depends(get_db)):
    file_hash = validate_file_hash(file_hash)
    cached = get_cached_visualization(file_hash, "columns")
    if cached and not export:
        return Response(content=cached, media_type="application/json")

    rec = get_record_by_hash_or_task(db, file_hash)
    if not rec:
        logger.error(f"Record not found for hash: {file_hash}")
        raise HTTPException(status_code=404, detail="Record not found")

    try:
        analysis_summary = json.loads(rec.analysis_summary or '{}', strict=False)
        quality_report = analysis_summary.get("quality_report", {})
        dtype_counts = {
            "numeric": len(quality_report.get("numeric_columns", [])),
            "categorical": len(quality_report.get("categorical_columns", [])),
            "text": 0
        }
    except json.JSONDecodeError:
        logger.error(f"Invalid analysis_summary for hash: {file_hash}")
        dtype_counts = {"numeric": 0, "categorical": 0, "text": 0}

    data = {
        "Column Type": list(dtype_counts.keys()),
        "Count": list(dtype_counts.values())
    }
    df = pd.DataFrame(data)
    fig = px.bar(
        df,
        x="Column Type",
        y="Count",
        title=f"Column Type Distribution (Hash: {file_hash[:8]}...)",
        color="Column Type",
        color_discrete_map={"numeric": "#1F77B4", "categorical": "#FF7F0E", "text": "#2CA02C"}
    )
    fig.update_layout(margin=dict(t=50, b=50, l=50, r=50))
    
    if export in ["png", "json"]:
        export_data = export_visualization(fig, export)
        return Response(
            content=export_data,
            media_type="image/png" if export == "png" else "application/json",
            headers={"Content-Disposition": f"attachment; filename=columns_{file_hash}.{export}"}
        )

    plot_json = pio.to_json(fig)
    cache_visualization(file_hash, "columns", plot_json)
    return Response(content=plot_json, media_type="application/json")

@router.get("/visualization/{file_hash}/trust_score_radar")
async def trust_score_radar(file_hash: str, export: str = None, db: Session = Depends(get_db)):
    file_hash = validate_file_hash(file_hash)
    cached = get_cached_visualization(file_hash, "trust_score_radar")
    if cached and not export:
        return Response(content=cached, media_type="application/json")

    rec = get_record_by_hash_or_task(db, file_hash)
    if not rec:
        logger.error(f"Record not found for hash: {file_hash}")
        raise HTTPException(status_code=404, detail="Record not found")

    categories = ["Completeness", "Consistency", "Accuracy", "Uniqueness", "Timeliness"]
    scores = [rec.trust_score * r for r in [0.9, 0.8, 0.85, 0.75, 0.65]]
    df = pd.DataFrame({"Category": categories, "Score": scores})
    fig = px.line_polar(
        df,
        r="Score",
        theta="Category",
        line_close=True,
        title=f"Trust Score Breakdown (Hash: {file_hash[:8]}...)",
        color_discrete_sequence=["#636EFA"]
    )
    fig.update_layout(
        polar=dict(radialaxis=dict(range=[0, 100])),
        margin=dict(t=50, b=50, l=50, r=50)
    )
    
    if export in ["png", "json"]:
        export_data = export_visualization(fig, export)
        return Response(
            content=export_data,
            media_type="image/png" if export == "png" else "application/json",
            headers={"Content-Disposition": f"attachment; filename=trust_score_{file_hash}.{export}"}
        )

    plot_json = pio.to_json(fig)
    cache_visualization(file_hash, "trust_score_radar", plot_json)
    return Response(content=plot_json, media_type="application/json")

@router.get("/visualization/trust_score_trend")
async def trust_score_trend(export: str = None, db: Session = Depends(get_db)):
    cached = get_cached_visualization("all", "trust_score_trend")
    if cached and not export:
        return Response(content=cached, media_type="application/json")

    records = db.query(FileHash).all()
    if not records:
        logger.error("No datasets found for trend analysis")
        raise HTTPException(status_code=404, detail="No datasets found")

    data = []
    for rec in records:
        try:
            summary = json.loads(rec.analysis_summary or '{}', strict=False)
            data.append({
                "file_hash": rec.file_hash[:8],
                "trust_score": rec.trust_score,
                "analysis_time": summary.get("analysis_time", pd.Timestamp.now().isoformat())
            })
        except json.JSONDecodeError:
            continue

    df = pd.DataFrame(data)
    df["analysis_time"] = pd.to_datetime(df["analysis_time"])
    df = df.sort_values("analysis_time")
    fig = px.line(
        df,
        x="analysis_time",
        y="trust_score",
        text="file_hash",
        title="Trust Score Trend Across Datasets",
        color_discrete_sequence=["#636EFA"],
        labels={"analysis_time": "Analysis Time", "trust_score": "Trust Score"}
    )
    fig.update_traces(textposition="top center")
    fig.update_layout(
        height=600,
        width=1200,
        margin=dict(t=100, b=50, l=50, r=50),
        showlegend=False
    )

    if export in ["png", "json"]:
        export_data = export_visualization(fig, export)
        return Response(
            content=export_data,
            media_type="image/png" if export == "png" else "application/json",
            headers={"Content-Disposition": f"attachment; filename=trust_score_trend.{export}"}
        )

    plot_json = pio.to_json(fig)
    cache_visualization("all", "trust_score_trend", plot_json)
    return Response(content=plot_json, media_type="application/json")

@router.get("/visualization/{file_hash}/dashboard")
async def visualization_dashboard(file_hash: str, export: str = None, db: Session = Depends(get_db)):
    file_hash = validate_file_hash(file_hash)
    cached = get_cached_visualization(file_hash, "dashboard")
    if cached and not export:
        return Response(content=cached, media_type="application/json")

    rec = get_record_by_hash_or_task(db, file_hash)
    if not rec:
        logger.error(f"Record not found for hash: {file_hash}")
        raise HTTPException(status_code=404, detail="Record not found")

    try:
        analysis_summary = json.loads(rec.analysis_summary or '{}', strict=False)
        recommendations = generate_recommendations(analysis_summary)
    except json.JSONDecodeError:
        logger.error(f"Invalid analysis_summary for hash: {file_hash}")
        recommendations = ["No recommendations available due to invalid analysis data"]

    fig = make_subplots(
        rows=2, cols=2,
        specs=[[{"type": "pie"}, {"type": "bar"}], [{"type": "polar"}, {"type": "table"}]],
        subplot_titles=("Missing vs Present", "Column Distribution", "Trust Score Breakdown", "Recommendations")
    )

    quality_report = analysis_summary.get("quality_report", {})
    missing_percent = sum(quality_report.get("missing_values", {}).values()) / sum(quality_report.get("unique_counts", {}).values()) * 100 if quality_report.get("unique_counts", {}) else 0
    data_missing = {"Missing": missing_percent, "Present": max(0.0, 100 - missing_percent)}
    df_missing = pd.DataFrame(list(data_missing.items()), columns=["Status", "Count"])
    pie = px.pie(df_missing, names="Status", values="Count", color_discrete_sequence=["#FF6B6B", "#4ECDC4"])
    for trace in pie.data:
        fig.add_trace(trace, row=1, col=1)

    dtype_counts = {
        "numeric": len(quality_report.get("numeric_columns", [])),
        "categorical": len(quality_report.get("categorical_columns", [])),
        "text": 0
    }
    df_columns = pd.DataFrame({
        "Column Type": list(dtype_counts.keys()),
        "Count": list(dtype_counts.values())
    })
    bar = px.bar(df_columns, x="Column Type", y="Count", color="Column Type",
                 color_discrete_map={"numeric": "#1F77B4", "categorical": "#FF7F0E", "text": "#2CA02C"})
    for trace in bar.data:
        fig.add_trace(trace, row=1, col=2)

    categories = ["Completeness", "Consistency", "Accuracy", "Uniqueness", "Timeliness"]
    scores = [rec.trust_score * r for r in [0.9, 0.8, 0.85, 0.75, 0.65]]
    df_radar = pd.DataFrame({"Category": categories, "Score": scores})
    radar = px.line_polar(df_radar, r="Score", theta="Category", line_close=True, color_discrete_sequence=["#636EFA"])
    for trace in radar.data:
        fig.add_trace(trace, row=2, col=1)

    fig.add_trace(
        go.Table(
            header=dict(values=["Recommendations"], font=dict(size=12), align="left"),
            cells=dict(values=[recommendations], align="left")
        ),
        row=2, col=2
    )

    fig.update_layout(
        title_text=f"DataTrust Dashboard (Hash: {file_hash[:8]}...)",
        height=800,
        width=1200,
        margin=dict(t=100, b=50, l=50, r=50),
        showlegend=True
    )

    if export in ["png", "json"]:
        export_data = export_visualization(fig, export)
        return Response(
            content=export_data,
            media_type="image/png" if export == "png" else "application/json",
            headers={"Content-Disposition": f"attachment; filename=dashboard_{file_hash}.{export}"}
        )

    plot_json = pio.to_json(fig)
    cache_visualization(file_hash, "dashboard", plot_json)
    return Response(content=plot_json, media_type="application/json")