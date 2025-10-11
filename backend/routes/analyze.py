import dask.dataframe as dd
import numpy as np
from scipy import stats
from sklearn.ensemble import IsolationForest
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
import logging
from typing import Dict, List, Optional
import hashlib
import redis
import json
from joblib import Parallel, delayed
import pandas as pd

logger = logging.getLogger("datatrust.analyzer")

class AdvancedDataAnalyzer:
    def __init__(self, redis_host: str = "localhost", redis_port: int = 6379):
        self.redis = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)
        self.scaler = StandardScaler()
        logger.info("AdvancedDataAnalyzer initialized")

    def hash_dataset(self, data: dd.DataFrame) -> str:
        """Generate SHA-256 hash of the dataset."""
        try:
            sample_size = min(1000, len(data))
            sample_data = data.head(sample_size).to_json(lines=True, orient='records').encode()
            return hashlib.sha256(sample_data).hexdigest()
        except Exception as e:
            logger.error(f"Error hashing dataset: {e}")
            raise

    def preprocess_numeric_columns(self, data: dd.DataFrame) -> dd.DataFrame:
        """Attempt to convert potential numeric columns to float64 or int64."""
        potential_numeric = [
            'sport', 'dsport', 'dur', 'sbytes', 'dbytes', 'sttl', 'dttl', 'sloss', 'dloss',
            'sload', 'dload', 'spkts', 'dpkts', 'swin', 'dwin', 'stcpb', 'dtcpb', 'smeansz',
            'dmeansz', 'trans_depth', 'res_bdy_len', 'sjit', 'djit', 'stime', 'ltime',
            'sintpkt', 'dintpkt', 'tcprtt', 'synack', 'ackdat', 'ct_state_ttl', 'ct_flw_http_mthd',
            'is_ftp_login', 'ct_ftp_cmd', 'ct_srv_src', 'ct_srv_dst', 'ct_dst_ltm', 'ct_src_ltm',
            'ct_src_dport_ltm', 'ct_dst_sport_ltm', 'ct_dst_src_ltm'
        ]
        for col in potential_numeric:
            if col in data.columns:
                try:
                    data[col] = data[col].map_partitions(lambda df: pd.to_numeric(df[col], errors='coerce'))
                    logger.info(f"Converted column {col} to numeric")
                except Exception as e:
                    logger.warning(f"Failed to convert column {col} to numeric: {e}")
        return data

    def check_data_quality(self, data: dd.DataFrame) -> Dict:
        """Perform comprehensive data quality checks using Dask."""
        try:
            data = self.preprocess_numeric_columns(data)
            quality_report = {
                "missing_values": data.isna().sum().compute().to_dict(),
                "duplicates": 0,
                "numeric_columns": data.select_dtypes(include=['float64', 'int64']).columns.tolist(),
                "categorical_columns": data.select_dtypes(include=['object']).columns.tolist(),
                "unique_counts": data.nunique().compute().to_dict(),
                "outliers": {},
                "normality_test": {}
            }
            
            try:
                duplicates = data.map_partitions(lambda df: df.duplicated().sum()).compute().sum()
                quality_report["duplicates"] = int(duplicates)
            except Exception as e:
                logger.warning(f"Failed to compute duplicates: {e}. Setting duplicates to 0.")
                quality_report["duplicates"] = 0

            for col in quality_report["numeric_columns"]:
                col_data = data[col].dropna().compute()
                if len(col_data) > 1000:
                    col_data = col_data.sample(1000, random_state=42)
                
                if len(col_data) > 3:
                    _, p_value = stats.ks_2samp(col_data, stats.norm.rvs(loc=col_data.mean(), scale=col_data.std(), size=len(col_data)))
                    quality_report["normality_test"][col] = {"p_value": float(p_value), "is_normal": str(p_value > 0.05)}
                
                Q1, Q3 = col_data.quantile([0.25, 0.75])
                IQR = Q3 - Q1
                outliers = ((col_data < (Q1 - 1.5 * IQR)) | (col_data > (Q3 + 1.5 * IQR))).sum()
                quality_report["outliers"][col] = int(outliers)
            
            logger.info(f"Numeric columns detected: {quality_report['numeric_columns']}")
            return quality_report
        except Exception as e:
            logger.error(f"Error in data quality check: {e}")
            raise

    def detect_anomalies(self, data: dd.DataFrame, contamination: float = 0.1) -> List[int]:
        """Detect anomalies using Isolation Forest with subsampling."""
        try:
            data = self.preprocess_numeric_columns(data)
            numeric_data = data.select_dtypes(include=['float64', 'int64']).dropna().compute()
            if numeric_data.empty:
                logger.warning("No numeric data for anomaly detection")
                return []
            
            if len(numeric_data) > 10000:
                numeric_data = numeric_data.sample(10000, random_state=42)
            
            scaled_data = self.scaler.fit_transform(numeric_data)
            model = IsolationForest(contamination=contamination, random_state=42, n_jobs=-1)
            predictions = model.fit_predict(scaled_data)
            anomalies = numeric_data.index[predictions == -1].tolist()
            logger.info(f"Detected {len(anomalies)} anomalies")
            return anomalies
        except Exception as e:
            logger.error(f"Error in anomaly detection: {e}")
            raise

    def cluster_data(self, data: dd.DataFrame, eps: float = 0.5, min_samples: int = 5) -> Dict:
        """Cluster data using DBSCAN with subsampling."""
        try:
            data = self.preprocess_numeric_columns(data)
            numeric_data = data.select_dtypes(include=['float64', 'int64']).dropna().compute()
            if numeric_data.empty:
                logger.warning("No numeric data for clustering")
                return {"labels": [], "n_clusters": 0}
            
            if len(numeric_data) > 10000:
                numeric_data = numeric_data.sample(10000, random_state=42)
            
            scaled_data = self.scaler.fit_transform(numeric_data)
            dbscan = DBSCAN(eps=eps, min_samples=min_samples, n_jobs=-1)
            labels = dbscan.fit_predict(scaled_data)
            n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
            logger.info(f"Found {n_clusters} clusters")
            return {"labels": labels.tolist(), "n_clusters": n_clusters}
        except Exception as e:
            logger.error(f"Error in clustering: {e}")
            raise

    def calculate_trust_score(self, quality_report: Dict, anomalies: List[int], clusters: Dict) -> float:
        """Calculate trust score based on quality metrics."""
        try:
            score = 100.0
            total_values = sum(quality_report["unique_counts"].values())
            
            missing_ratio = sum(quality_report["missing_values"].values()) / total_values if total_values > 0 else 0
            score -= missing_ratio * 30
            
            duplicate_ratio = quality_report["duplicates"] / total_values if total_values > 0 else 0
            score -= duplicate_ratio * 20
            
            anomaly_ratio = len(anomalies) / total_values if total_values > 0 else 0
            score -= anomaly_ratio * 30
            
            if clusters["n_clusters"] > 1:
                score += min(clusters["n_clusters"] * 5, 20)
            
            return max(0.0, min(score, 100.0))
        except Exception as e:
            logger.error(f"Error calculating trust score: {e}")
            raise

    def process_analysis(self, data: dd.DataFrame) -> Dict:
        """Perform full analysis pipeline with caching."""
        try:
            file_hash = self.hash_dataset(data)
            cache_key = f"analysis:{file_hash}"
            
            cached_result = self.redis.get(cache_key)
            if cached_result:
                logger.info(f"Returning cached analysis for {file_hash}")
                return json.loads(cached_result, strict=False)
            
            quality_report = self.check_data_quality(data)
            anomalies = self.detect_anomalies(data)
            clusters = self.cluster_data(data)
            trust_score = self.calculate_trust_score(quality_report, anomalies, clusters)
            
            result = {
                "file_hash": file_hash,
                "quality_report": quality_report,
                "anomalies": anomalies,
                "clusters": clusters,
                "trust_score": float(trust_score),
                "grade": self._assign_grade(trust_score),
                "analysis_time": pd.Timestamp.now().isoformat()
            }
            
            self.redis.setex(cache_key, 3600, json.dumps(result, default=str))
            logger.info(f"Analysis completed for {file_hash}, trust score: {trust_score}")
            return result
        except Exception as e:
            logger.error(f"Error processing analysis: {e}")
            raise

    def _assign_grade(self, score: float) -> str:
        """Assign grade based on trust score."""
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"

    def parallel_process(self, datasets: List[dd.DataFrame]) -> List[Dict]:
        """Process multiple datasets in parallel."""
        try:
            results = Parallel(n_jobs=-1)(delayed(self.process_analysis)(data) for data in datasets)
            return results
        except Exception as e:
            logger.error(f"Error in parallel processing: {e}")
            raise