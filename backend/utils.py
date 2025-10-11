import hashlib
from fastapi import HTTPException
from backend.database import Base, engine
import logging

logger = logging.getLogger("datatrust.utils")

def compute_file_hash(file_contents: bytes) -> str:
    """Compute SHA256 hash of file contents."""
    return hashlib.sha256(file_contents).hexdigest()

def validate_file_size(file_contents: bytes):
    """Validate file size is within acceptable limits (1GB)."""
    max_size = 1024 * 1024 * 1024  # 1GB
    if len(file_contents) > max_size:
        logger.error(f"File size {len(file_contents)} exceeds 1GB limit")
        raise HTTPException(status_code=400, detail="File size exceeds 1GB limit")

def init_db():
    """Initialize database tables."""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise
# from substrateinterface import SubstrateInterface, Keypair
# from hashlib import sha256
# import json

# def push_to_chain(file_hash):
#     substrate = SubstrateInterface(
#         url="wss://rpc.polkadot.io",  # or a testnet RPC
#         type_registry_preset="polkadot"
#     )
#     keypair = Keypair.create_from_mnemonic("<your-test-wallet-mnemonic>")
#     call = substrate.compose_call(
#         call_module='System',
#         call_function='remark',
#         call_params={'remark': file_hash}
#     )
#     extrinsic = substrate.create_signed_extrinsic(call=call, keypair=keypair)
#     receipt = substrate.submit_extrinsic(extrinsic, wait_for_inclusion=True)
#     print("Pushed hash to chain:", file_hash, receipt.extrinsic_hash)
#     return receipt.extrinsic_hash
#2
# import numpy as np
# import pandas as pd
# from scipy import stats
# from sklearn.ensemble import IsolationForest
# from sklearn.preprocessing import StandardScaler
# from sklearn.feature_selection import mutual_info_classif, mutual_info_regression
# from sklearn.covariance import MinCovDet
# from statsmodels.stats.outliers_influence import variance_inflation_factor
# from statsmodels.tools.tools import add_constant
# from scipy.stats import entropy as scipy_entropy, anderson, kstest
# from statsmodels.stats.diagnostic import het_breuschpagan
# from statsmodels.tsa.stattools import adfuller
# import io
# import json
# import logging
# import hashlib
# import chardet
# from datetime import datetime, timedelta
# from typing import Dict, Any, List, Tuple, Optional
# from joblib import Parallel, delayed
# import matplotlib.pyplot as plt
# import seaborn as sns
# from functools import lru_cache
# import base64
# from io import BytesIO

# logger = logging.getLogger("datatrust.utils")
# logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

# class AdvancedDataQualityAnalyzer:
#     """Advanced data quality analyzer for Polkadot-based data trust applications."""
    
#     def __init__(self, n_jobs: int = -1):
#         self.quality_metrics = {}
#         self.supported_formats = {
#             'csv': {'delimiter': ',', 'extensions': ['.csv']},
#             'tsv': {'delimiter': '\t', 'extensions': ['.tsv', '.tab']},
#             'txt': {'delimiter': None, 'extensions': ['.txt']},
#             'json': {'delimiter': None, 'extensions': ['.json', '.jsonl']},
#             'excel': {'delimiter': None, 'extensions': ['.xlsx', '.xls']}
#         }
#         self.n_jobs = n_jobs  # Parallel processing jobs
    
#     def detect_file_format(self, filename: str, content: bytes) -> str:
#         """Auto-detect file format based on extension or content analysis."""
#         filename_lower = filename.lower()
#         for format_name, config in self.supported_formats.items():
#             for ext in config['extensions']:
#                 if filename_lower.endswith(ext):
#                     return format_name
        
#         if filename_lower.endswith('.txt'):
#             try:
#                 sample_text = content[:4096].decode('utf-8', errors='ignore')
#                 lines = sample_text.split('\n')[:10]
#                 if len(lines) > 1:
#                     comma_count = lines[0].count(',')
#                     tab_count = lines[0].count('\t')
#                     if tab_count > comma_count and tab_count > 0:
#                         return 'tsv'
#                     elif comma_count > 0:
#                         return 'csv'
#             except Exception as e:
#                 logger.warning(f"Text file format detection failed: {str(e)}")
#         return 'txt'
    
#     def decode_content(self, content: bytes) -> str:
#         """Auto-detect encoding and decode content to string."""
#         try:
#             return content.decode('utf-8')
#         except UnicodeDecodeError:
#             try:
#                 encoding = chardet.detect(content[:4096])['encoding']
#                 return content.decode(encoding or 'utf-8', errors='replace')
#             except Exception as e:
#                 logger.error(f"Content decoding failed: {str(e)}")
#                 return content.decode('utf-8', errors='replace')
    
#     def parse_content(self, content: str, filename: str, format_type: str) -> pd.DataFrame:
#         """Parse content into a pandas DataFrame based on detected format."""
#         try:
#             if format_type == 'csv':
#                 return pd.read_csv(io.StringIO(content), low_memory=False, parse_dates=True, dtype_backend='numpy_nullable')
#             elif format_type == 'tsv':
#                 return pd.read_csv(io.StringIO(content), delimiter='\t', low_memory=False, parse_dates=True, dtype_backend='numpy_nullable')
#             elif format_type == 'json':
#                 try:
#                     return pd.read_json(io.StringIO(content))
#                 except:
#                     lines = [json.loads(line) for line in content.strip().split('\n') if line.strip()]
#                     return pd.DataFrame(lines)
#             elif format_type == 'excel':
#                 return pd.read_excel(io.BytesIO(content.encode('utf-8') if isinstance(content, str) else content))
#             else:
#                 sample_lines = content.split('\n')[:5]
#                 if len(sample_lines) > 1:
#                     first_line = sample_lines[0]
#                     delimiters = [',', '\t', ';', '|']
#                     delimiter_counts = {delim: first_line.count(delim) for delim in delimiters}
#                     best_delimiter = max(delimiter_counts, key=delimiter_counts.get)
#                     if delimiter_counts[best_delimiter] > 0:
#                         return pd.read_csv(io.StringIO(content), delimiter=best_delimiter, low_memory=False, parse_dates=True, dtype_backend='numpy_nullable')
#                 return pd.DataFrame({'text_content': content.split('\n')})
#         except Exception as e:
#             logger.error(f"Error parsing {format_type} file: {str(e)}")
#             raise ValueError(f"Failed to parse {format_type} file: {str(e)}")
    
#     @lru_cache(maxsize=32)
#     def compute_comprehensive_signals(self, data: bytes, filename: str) -> Dict[str, Any]:
#         """Perform advanced data quality and anomaly detection with caching."""
#         try:
#             start_time = datetime.now()
#             format_type = self.detect_file_format(filename, data)
#             decoded_content = self.decode_content(data)
#             df = self.parse_content(decoded_content, filename, format_type)
            
#             if df.empty:
#                 return {"error": "Empty dataset", "trust_score": 0}
            
#             signals = {
#                 "file_info": {
#                     "filename": filename,
#                     "format": format_type,
#                     "size_bytes": len(data),
#                     "encoding": chardet.detect(data[:4096])['encoding'] or 'unknown'
#                 },
#                 "basic_stats": self._compute_basic_stats(df),
#                 "data_quality": self._compute_data_quality_metrics(df),
#                 "anomaly_detection": self._detect_anomalies(df),
#                 "statistical_properties": self._statistical_analysis(df),
#                 "temporal_analysis": self._temporal_analysis(df),
#                 "feature_analysis": self._feature_analysis(df),
#                 "data_freshness": self._compute_freshness_score(),
#                 "provenance_score": self._compute_provenance_score(df, filename),
#                 "visualizations": self._generate_visualizations(df),
#                 "processing_time_ms": (datetime.now() - start_time).total_seconds() * 1000
#             }
            
#             signals["trust_score"] = self._compute_trust_score(signals)
#             signals["quality_grade"] = self._get_quality_grade(signals["trust_score"])
#             signals["data_category"] = self._infer_data_category(signals)
            
#             return signals
            
#         except Exception as e:
#             logger.error(f"Quality analysis error: {str(e)}")
#             return {"error": str(e), "trust_score": 0}
    
#     def _compute_basic_stats(self, df: pd.DataFrame) -> Dict[str, Any]:
#         """Compute comprehensive statistical overview with enhanced type detection."""
#         numeric_cols = df.select_dtypes(include=[np.number]).columns
#         categorical_cols = df.select_dtypes(include=['object', 'category']).columns
#         datetime_cols = df.select_dtypes(include=['datetime64']).columns
        
#         column_types = {}
#         for col in df.columns:
#             col_data = df[col].dropna()
#             if len(col_data) == 0:
#                 column_types[col] = "empty"
#                 continue
                
#             dtype = str(df[col].dtype)
#             if dtype in ('object', 'string', 'category'):
#                 try:
#                     pd.to_numeric(col_data, errors='raise')
#                     column_types[col] = "numeric_string"
#                 except:
#                     try:
#                         pd.to_datetime(col_data, format="%Y-%m-%d", errors='raise')
#                         column_types[col] = "datetime_string"
#                     except:
#                         unique_vals = col_data.unique()
#                         if len(unique_vals) <= 2 and all(str(val).lower() in ['true', 'false', '0', '1', 'yes', 'no'] for val in unique_vals):
#                             column_types[col] = "boolean_string"
#                         else:
#                             column_types[col] = "categorical"
#             else:
#                 column_types[col] = dtype
        
#         return {
#             "row_count": len(df),
#             "column_count": len(df.columns),
#             "numeric_columns": len(numeric_cols),
#             "categorical_columns": len(categorical_cols),
#             "datetime_columns": len(datetime_cols),
#             "memory_usage_mb": round(df.memory_usage(deep=True).sum() / (1024**2), 2),
#             "data_density": self._compute_data_density(df),
#             "column_names": list(df.columns),
#             "data_types": {col: str(dtype) for col, dtype in df.dtypes.items()},
#             "advanced_types": column_types
#         }
    
#     def _compute_data_density(self, df: pd.DataFrame) -> float:
#         """Compute data density (non-null percentage)."""
#         total_cells = df.shape[0] * df.shape[1]
#         if total_cells == 0:
#             return 0.0
#         non_null_count = total_cells - df.isnull().sum().sum()
#         return round((non_null_count / total_cells) * 100, 2)
    
#     def _compute_data_quality_metrics(self, df: pd.DataFrame) -> Dict[str, Any]:
#         """Advanced data quality assessment with parallel processing."""
#         total_cells = df.shape[0] * df.shape[1]
#         null_count = df.isnull().sum().sum()
#         duplicate_rows = df.duplicated().sum()
        
#         def analyze_column(col: str) -> Tuple[str, Dict]:
#             col_data = df[col]
#             unique_count = col_data.nunique()
#             null_percentage = (col_data.isnull().sum() / len(df)) * 100
#             return col, {
#                 "null_percentage": round(null_percentage, 2),
#                 "unique_ratio": round(unique_count / len(df), 4) if len(df) > 0 else 0,
#                 "data_type": str(col_data.dtype),
#                 "entropy": self._compute_entropy(col_data) if col_data.dtype in ('object', 'string', 'category') else None,
#                 "value_distribution": self._compute_value_distribution(col_data),
#                 "sample_values": list(col_data.dropna().head(5).astype(str)) if len(col_data) > 0 else [],
#                 "quality_flags": self._get_quality_flags(col_data, null_percentage, unique_count)
#             }
        
#         column_quality = dict(Parallel(n_jobs=self.n_jobs)(
#             delayed(analyze_column)(col) for col in df.columns
#         ))
        
#         return {
#             "completeness_score": round(((total_cells - null_count) / total_cells) * 100, 2) if total_cells > 0 else 0,
#             "null_percentage": round((null_count / total_cells) * 100, 2) if total_cells > 0 else 100,
#             "duplicate_percentage": round((duplicate_rows / len(df)) * 100, 2) if len(df) > 0 else 0,
#             "column_quality": column_quality,
#             "schema_consistency": self._check_schema_consistency(df),
#             "pattern_consistency": self._check_pattern_consistency(df),
#             "robustness_score": self._compute_robustness_score(df)
#         }
    
#     def _get_quality_flags(self, col_data: pd.Series, null_percentage: float, unique_count: int) -> List[str]:
#         """Get quality flags for a column."""
#         flags = []
#         if null_percentage > 50:
#             flags.append("HIGH_NULL_PERCENTAGE")
#         if null_percentage > 90:
#             flags.append("CRITICAL_NULL_PERCENTAGE")
#         if unique_count == 1:
#             flags.append("CONSTANT_COLUMN")
#         elif unique_count == len(col_data):
#             flags.append("ALL_UNIQUE_VALUES")
#         if col_data.dtype in ('object', 'string', 'category') and len(col_data) > 0:
#             type_counts = col_data.apply(type).value_counts()
#             if len(type_counts) > 1:
#                 flags.append("MIXED_DATA_TYPES")
#         return flags
    
#     def _compute_value_distribution(self, col_data: pd.Series) -> Dict[str, Any]:
#         """Compute value distribution metrics."""
#         if len(col_data.dropna()) == 0:
#             return {}
#         value_counts = col_data.value_counts()
#         top_values = value_counts.head(5).to_dict()
#         return {
#             "top_values": {str(k): int(v) for k, v in top_values.items()},
#             "value_count": len(value_counts),
#             "most_frequent": str(value_counts.index[0]) if len(value_counts) > 0 else None,
#             "least_frequent": str(value_counts.index[-1]) if len(value_counts) > 0 else None
#         }
    
#     def _compute_entropy(self, data: pd.Series) -> float:
#         """Compute entropy for categorical data."""
#         try:
#             value_counts = data.value_counts(normalize=True)
#             return round(scipy_entropy(value_counts, base=2), 4)
#         except:
#             return 0.0
    
#     def _check_schema_consistency(self, df: pd.DataFrame) -> Dict[str, Any]:
#         """Check schema consistency across dataset."""
#         consistency_issues = []
#         for col in df.columns:
#             if df[col].dtype in ('object', 'string', 'category'):
#                 numeric_count = pd.to_numeric(df[col], errors='coerce').notna().sum()
#                 if 0 < numeric_count < len(df):
#                     consistency_issues.append(f"Mixed numeric/text in '{col}'")
#                 sample_values = df[col].dropna().head(100)
#                 if len(sample_values) > 0:
#                     lengths = sample_values.astype(str).str.len()
#                     if lengths.std() > lengths.mean() * 0.5:
#                         consistency_issues.append(f"Inconsistent formatting in '{col}'")
#         return {
#             "score": max(0, 100 - (len(consistency_issues) * 10)),
#             "issues": consistency_issues,
#             "is_consistent": len(consistency_issues) == 0
#         }
    
#     def _check_pattern_consistency(self, df: pd.DataFrame) -> Dict[str, Any]:
#         """Check pattern consistency in text columns."""
#         pattern_issues = []
#         for col in df.select_dtypes(include=['object', 'string', 'category']).columns:
#             sample_data = df[col].dropna().head(100)
#             if len(sample_data) < 2:
#                 continue
#             email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
#             email_count = sample_data.str.contains(email_pattern, na=False).sum()
#             if 0 < email_count < len(sample_data):
#                 pattern_issues.append(f"Mixed email/non-email in '{col}'")
#         return {
#             "score": max(0, 100 - (len(pattern_issues) * 15)),
#             "issues": pattern_issues
#         }
    
#     def _compute_robustness_score(self, df: pd.DataFrame) -> float:
#         """Compute robustness score using statistical tests."""
#         numeric_df = df.select_dtypes(include=[np.number])
#         if numeric_df.empty or len(numeric_df) < 10:
#             return 50.0
#         robustness = 100.0
#         for col in numeric_df.columns:
#             col_data = numeric_df[col].dropna()
#             if len(col_data) < 10:
#                 continue
#             try:
#                 X = add_constant(np.arange(len(col_data)))
#                 _, p_value, _, _ = het_breuschpagan(col_data, X)
#                 if p_value < 0.05:
#                     robustness -= 10
#             except:
#                 continue
#         return max(0, min(100, robustness))
    
#     def _detect_anomalies(self, df: pd.DataFrame) -> Dict[str, Any]:
#         """Advanced anomaly detection with robust covariance."""
#         numeric_df = df.select_dtypes(include=[np.number])
#         if numeric_df.empty or len(numeric_df) < 10:
#             return {
#                 "anomaly_score": 0,
#                 "anomalies_detected": 0,
#                 "statistical_outliers": 0,
#                 "anomaly_methods_used": ["insufficient_data"]
#             }
        
#         try:
#             numeric_clean = numeric_df.fillna(numeric_df.median())
            
#             # Isolation Forest
#             iso_forest = IsolationForest(contamination=0.1, random_state=42, n_jobs=self.n_jobs)
#             iso_scores = iso_forest.fit_predict(numeric_clean)
#             iso_anomaly_count = (iso_scores == -1).sum()
            
#             # Robust Covariance (MinCovDet)
#             robust_cov = MinCovDet(support_fraction=0.75, random_state=42)
#             robust_cov.fit(numeric_clean)
#             distances = robust_cov.mahalanobis(numeric_clean)
#             threshold = np.percentile(distances, 95)
#             robust_anomaly_count = (distances > threshold).sum()
            
#             # Statistical outliers (Z-score)
#             scaler = StandardScaler()
#             scaled_data = scaler.fit_transform(numeric_clean)
#             z_scores = np.abs(stats.zscore(scaled_data, nan_policy='omit'))
#             statistical_outliers = (z_scores > 3).sum()
            
#             # KS Test for normality
#             ks_results = {}
#             for col in numeric_clean.columns:
#                 if len(numeric_clean[col].dropna()) > 10:
#                     stat, p_value = kstest(numeric_clean[col].dropna(), 'norm', args=(numeric_clean[col].mean(), numeric_clean[col].std()))
#                     ks_results[col] = {"p_value": round(p_value, 4), "is_normal": p_value > 0.05}
            
#             anomaly_score = round(max((iso_anomaly_count / len(df)) * 100, (robust_anomaly_count / len(df)) * 100), 2)
            
#             return {
#                 "anomaly_score": anomaly_score,
#                 "anomalies_detected": int(max(iso_anomaly_count, robust_anomaly_count)),
#                 "statistical_outliers": int(statistical_outliers),
#                 "anomaly_methods_used": ["isolation_forest", "robust_covariance", "z_score", "ks_test"],
#                 "ks_test_results": ks_results,
#                 "risk_level": "HIGH" if anomaly_score > 20 else "MEDIUM" if anomaly_score > 5 else "LOW"
#             }
#         except Exception as e:
#             logger.warning(f"Anomaly detection failed: {str(e)}")
#             return {
#                 "anomaly_score": 0,
#                 "anomalies_detected": 0,
#                 "statistical_outliers": 0,
#                 "anomaly_methods_used": ["failed"],
#                 "error": str(e)
#             }
    
#     def _feature_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
#         """Advanced feature analysis with mutual information."""
#         numeric_df = df.select_dtypes(include=[np.number])
#         if numeric_df.empty:
#             return {"message": "No numeric columns for feature analysis"}
        
#         try:
#             correlation_matrix = numeric_df.corr()
#             feature_importance = {}
#             if len(numeric_df) > 10 and numeric_df.shape[1] > 1:
#                 target_col = numeric_df.columns[0]
#                 X = numeric_df.drop(columns=[target_col]).fillna(0)
#                 y = numeric_df[target_col].fillna(0)
#                 if len(X.columns) > 0:
#                     mi_scores = mutual_info_regression(X, y, random_state=42)
#                     feature_importance = dict(zip(X.columns, mi_scores))
#             return {
#                 "correlation_matrix": correlation_matrix.to_dict(),
#                 "feature_importance": feature_importance,
#                 "highly_correlated_pairs": self._find_high_correlations(correlation_matrix)
#             }
#         except Exception as e:
#             logger.warning(f"Feature analysis failed: {str(e)}")
#             return {"error": f"Feature analysis failed: {str(e)}"}
    
#     def _find_high_correlations(self, corr_matrix: pd.DataFrame, threshold: float = 0.8) -> List[Dict]:
#         """Find highly correlated feature pairs."""
#         high_corr_pairs = []
#         if corr_matrix.empty:
#             return high_corr_pairs
#         for i in range(len(corr_matrix.columns)):
#             for j in range(i + 1, len(corr_matrix.columns)):
#                 if abs(corr_matrix.iloc[i, j]) > threshold:
#                     high_corr_pairs.append({
#                         "feature1": corr_matrix.columns[i],
#                         "feature2": corr_matrix.columns[j],
#                         "correlation": round(corr_matrix.iloc[i, j], 3)
#                     })
#         return high_corr_pairs
    
#     def _statistical_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
#         """Comprehensive statistical analysis with parallel processing."""
#         numeric_df = df.select_dtypes(include=[np.number])
#         if numeric_df.empty:
#             return {"message": "No numeric columns for statistical analysis"}
        
#         try:
#             correlation_matrix = numeric_df.corr()
#             correlation_strength = self._compute_correlation_strength(correlation_matrix)
            
#             def analyze_distribution(col: str) -> Tuple[str, Dict]:
#                 col_data = numeric_df[col].dropna()
#                 if len(col_data) < 2:
#                     return col, {}
#                 skewness = stats.skew(col_data)
#                 kurt = stats.kurtosis(col_data)
#                 return col, {
#                     "skewness": round(skewness, 4),
#                     "kurtosis": round(kurt, 4),
#                     "is_normal": self._is_normal_distribution(col_data),
#                     "mean": round(col_data.mean(), 4),
#                     "std": round(col_data.std(), 4),
#                     "cv": round(col_data.std() / col_data.mean(), 4) if col_data.mean() != 0 else float('inf'),
#                     "iqr": round(col_data.quantile(0.75) - col_data.quantile(0.25), 4)
#                 }
            
#             distribution_metrics = dict(Parallel(n_jobs=self.n_jobs)(
#                 delayed(analyze_distribution)(col) for col in numeric_df.columns
#             ))
#             multicollinearity = self._detect_multicollinearity(numeric_df)
            
#             return {
#                 "correlation_strength": correlation_strength,
#                 "distribution_metrics": distribution_metrics,
#                 "multicollinearity": multicollinearity,
#                 "stationarity": self._check_stationarity(numeric_df) if len(df) > 30 else {"message": "Insufficient data for stationarity test"}
#             }
#         except Exception as e:
#             logger.warning(f"Statistical analysis failed: {str(e)}")
#             return {"error": f"Statistical analysis failed: {str(e)}"}
    
#     def _compute_correlation_strength(self, corr_matrix: pd.DataFrame) -> Dict[str, Any]:
#         """Analyze correlation strength."""
#         if corr_matrix.empty:
#             return {"score": 0, "level": "LOW"}
#         corr_values = corr_matrix.abs().values
#         np.fill_diagonal(corr_values, np.nan)
#         strong_correlations = np.nansum(corr_values > 0.7)
#         total_possible = (corr_matrix.shape[0] * (corr_matrix.shape[0] - 1))
#         if total_possible == 0:
#             return {"score": 0, "level": "LOW"}
#         correlation_density = strong_correlations / total_possible
#         return {
#             "score": round(correlation_density * 100, 2),
#             "level": "HIGH" if correlation_density > 0.3 else "MEDIUM" if correlation_density > 0.1 else "LOW",
#             "strong_correlation_pairs": int(strong_correlations)
#         }
    
#     def _is_normal_distribution(self, data: pd.Series, alpha: float = 0.05) -> bool:
#         """Check normality using Anderson-Darling and KS tests."""
#         if len(data) < 3 or len(data) > 5000:
#             return False
#         try:
#             ad_result = anderson(data)
#             ks_stat, ks_p = kstest(data, 'norm', args=(data.mean(), data.std()))
#             return ad_result.statistic < ad_result.critical_values[2] and ks_p > alpha
#         except:
#             return False
    
#     def _detect_multicollinearity(self, numeric_df: pd.DataFrame) -> Dict[str, Any]:
#         """Detect multicollinearity using VIF."""
#         try:
#             numeric_clean = numeric_df.loc[:, numeric_df.std() > 0].fillna(numeric_df.median())
#             if numeric_clean.empty or numeric_clean.shape[1] < 2:
#                 return {"message": "Insufficient data for VIF calculation"}
#             X = add_constant(numeric_clean)
#             vif_data = {}
#             for i, col in enumerate(X.columns):
#                 if col == 'const':
#                     continue
#                 vif = variance_inflation_factor(X.values, i)
#                 vif_data[col] = round(vif, 2)
#             high_vif_count = sum(1 for vif in vif_data.values() if vif > 10)
#             return {
#                 "vif_scores": vif_data,
#                 "high_vif_count": high_vif_count,
#                 "has_multicollinearity": high_vif_count > 0
#             }
#         except Exception as e:
#             logger.warning(f"VIF calculation failed: {str(e)}")
#             return {"error": f"VIF calculation failed: {str(e)}"}
    
#     def _check_stationarity(self, numeric_df: pd.DataFrame) -> Dict[str, Any]:
#         """Check stationarity using ADF test."""
#         stationarity_results = {}
#         for col in numeric_df.columns:
#             col_data = numeric_df[col].dropna()
#             if len(col_data) < 50:
#                 continue
#             try:
#                 result = adfuller(col_data)
#                 stationarity_results[col] = {
#                     "p_value": round(result[1], 4),
#                     "is_stationary": result[1] < 0.05,
#                     "test_statistic": round(result[0], 4)
#                 }
#             except:
#                 stationarity_results[col] = {"error": "ADF test failed"}
#         return stationarity_results
    
#     def _temporal_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
#         """Analyze temporal patterns with enhanced date parsing."""
#         date_columns = []
#         date_formats = [
#             '%Y-%m-%d', '%Y-%m-%d %H:%M:%S', '%Y-%m-%dT%H:%M:%S',
#             '%d/%m/%Y', '%m/%d/%Y', '%Y/%m/%d'
#         ]
        
#         for col in df.columns:
#             if df[col].dtype in ('object', 'string'):
#                 for fmt in date_formats:
#                     try:
#                         pd.to_datetime(df[col], format=fmt, errors='raise')
#                         date_columns.append((col, fmt))
#                         break
#                     except:
#                         continue
#             elif 'datetime' in str(df[col].dtype):
#                 date_columns.append((col, None))
        
#         if not date_columns:
#             return {"has_temporal_data": False}
        
#         temporal_metrics = {}
#         for date_col, date_format in date_columns[:1]:
#             try:
#                 if date_format:
#                     dates = pd.to_datetime(df[date_col], format=date_format, errors='coerce')
#                 else:
#                     dates = df[date_col]
#                 valid_dates = dates.dropna()
#                 if len(valid_dates) < 2:
#                     continue
#                 temporal_metrics = {
#                     "has_temporal_data": True,
#                     "date_range": {
#                         "start": valid_dates.min().isoformat(),
#                         "end": valid_dates.max().isoformat(),
#                         "days_span": (valid_dates.max() - valid_dates.min()).days
#                     },
#                     "freshness_score": self._compute_temporal_freshness(valid_dates),
#                     "temporal_coverage": round((len(valid_dates) / len(df)) * 100, 2),
#                     "temporal_gaps": self._analyze_temporal_gaps(valid_dates)
#                 }
#                 break
#             except Exception as e:
#                 logger.warning(f"Temporal analysis failed for {date_col}: {str(e)}")
#         return temporal_metrics if temporal_metrics else {"has_temporal_data": False}
    
#     def _analyze_temporal_gaps(self, dates: pd.Series) -> Dict[str, Any]:
#         """Analyze gaps in temporal data."""
#         sorted_dates = dates.sort_values()
#         time_diffs = sorted_dates.diff().dropna()
#         if len(time_diffs) == 0:
#             return {}
#         return {
#             "avg_gap_hours": round(time_diffs.mean().total_seconds() / 3600, 2),
#             "max_gap_hours": round(time_diffs.max().total_seconds() / 3600, 2),
#             "min_gap_hours": round(time_diffs.min().total_seconds() / 3600, 2),
#             "gap_std_hours": round(time_diffs.std().total_seconds() / 3600, 2)
#         }
    
#     def _compute_temporal_freshness(self, dates: pd.Series) -> float:
#         """Compute data freshness."""
#         if dates.empty:
#             return 0.0
#         latest_date = dates.max()
#         days_since_latest = (datetime.now() - latest_date).days
#         if days_since_latest <= 1:
#             return 100.0
#         elif days_since_latest <= 7:
#             return 80.0
#         elif days_since_latest <= 30:
#             return 60.0
#         elif days_since_latest <= 90:
#             return 40.0
#         else:
#             return 20.0
    
#     def _compute_freshness_score(self) -> float:
#         """Compute default freshness score."""
#         return 85.0
    
#     def _compute_provenance_score(self, df: pd.DataFrame, filename: str) -> float:
#         """Compute blockchain-specific provenance score."""
#         score = 100.0
#         if df.empty or len(df) < 10:
#             score -= 30
#         if 'source' not in df.columns and 'provenance' not in df.columns:
#             score -= 20
#         if len(filename.split('/')) == 1:
#             score -= 10
#         return max(0, min(100, round(score, 2)))
    
#     def _generate_visualizations(self, df: pd.DataFrame) -> Dict[str, str]:
#         """Generate visualizations for demo purposes with robust error handling."""
#         visualizations = {}
#         numeric_df = df.select_dtypes(include=[np.number])
#         if numeric_df.empty:
#             return visualizations
        
#         try:
#             # Sample data for large datasets
#             sample_df = numeric_df.sample(n=min(10000, len(numeric_df)), random_state=42) if len(numeric_df) > 10000 else numeric_df
            
#             # Correlation Heatmap
#             plt.figure(figsize=(10, 8))
#             sns.heatmap(sample_df.corr(), annot=True, cmap='coolwarm', center=0, vmin=-1, vmax=1)
#             plt.title("Correlation Heatmap")
#             buffer = BytesIO()
#             plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
#             buffer.seek(0)
#             visualizations['correlation_heatmap'] = base64.b64encode(buffer.getvalue()).decode()
#             plt.close()
            
#             # Distribution Plot (first numeric column)
#             if len(sample_df.columns) > 0:
#                 col = sample_df.columns[0]
#                 plt.figure(figsize=(8, 6))
#                 sns.histplot(sample_df[col].dropna(), kde=True, bins=30)
#                 plt.title(f'Distribution of {col}')
#                 plt.xlabel(col)
#                 plt.ylabel('Frequency')
#                 buffer = BytesIO()
#                 plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
#                 buffer.seek(0)
#                 visualizations['distribution_plot'] = base64.b64encode(buffer.getvalue()).decode()
#                 plt.close()
                
#                 # Box Plot
#                 plt.figure(figsize=(8, 6))
#                 sns.boxplot(data=sample_df, orient='h')
#                 plt.title('Box Plot of Numeric Features')
#                 buffer = BytesIO()
#                 plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
#                 buffer.seek(0)
#                 visualizations['box_plot'] = base64.b64encode(buffer.getvalue()).decode()
#                 plt.close()
                
#         except Exception as e:
#             logger.warning(f"Visualization generation failed: {str(e)}")
#         return visualizations
    
#     def _infer_data_category(self, signals: Dict[str, Any]) -> str:
#         """Infer data category with enhanced keyword detection."""
#         basic_stats = signals.get("basic_stats", {})
#         column_names = [name.lower() for name in basic_stats.get("column_names", [])]
#         column_names_str = ' '.join(column_names)
        
#         categories = {
#             "financial": ['price', 'amount', 'transaction', 'currency', 'balance', 'revenue', 'profit', 'loss'],
#             "healthcare": ['patient', 'medical', 'diagnosis', 'treatment', 'hospital', 'health', 'symptom'],
#             "ecommerce": ['customer', 'order', 'product', 'sales', 'inventory', 'cart', 'purchase'],
#             "iot": ['sensor', 'reading', 'timestamp', 'device', 'measurement', 'temperature', 'pressure'],
#             "social_media": ['user', 'post', 'like', 'comment', 'follower', 'engagement'],
#             "blockchain": ['hash', 'block', 'transaction_id', 'wallet', 'chain', 'ledger']
#         }
        
#         for category, keywords in categories.items():
#             if any(keyword in column_names_str for keyword in keywords):
#                 return category
#         return "general"
    
#     def _compute_trust_score(self, signals: Dict[str, Any]) -> float:
#         """Compute trust score with detailed breakdown."""
#         weights = {
#             'completeness': 0.20,
#             'anomaly_free': 0.20,
#             'consistency': 0.20,
#             'freshness': 0.15,
#             'statistical_quality': 0.15,
#             'provenance': 0.10
#         }
        
#         completeness = signals["data_quality"]["completeness_score"]
#         anomaly_free = max(0, 100 - signals["anomaly_detection"]["anomaly_score"])
#         consistency = signals["data_quality"]["schema_consistency"]["score"]
#         freshness = signals.get("temporal_analysis", {}).get("freshness_score", 80)
#         statistical_quality = self._compute_statistical_quality(signals)
#         provenance = signals.get("provenance_score", 80)
        
#         scores = {
#             'completeness': completeness,
#             'anomaly_free': anomaly_free,
#             'consistency': consistency,
#             'freshness': freshness,
#             'statistical_quality': statistical_quality,
#             'provenance': provenance
#         }
        
#         trust_score = sum(scores[factor] * weight for factor, weight in weights.items())
#         signals["trust_score_breakdown"] = {k: round(v, 2) for k, v in scores.items()}
#         return max(0, min(100, round(trust_score, 2)))
    
#     def _compute_statistical_quality(self, signals: Dict[str, Any]) -> float:
#         """Compute statistical quality score."""
#         stats_props = signals["statistical_properties"]
#         if "error" in stats_props:
#             return 50.0
#         correlation_score = stats_props.get("correlation_strength", {}).get("score", 0)
#         correlation_quality = 100 - abs(correlation_score - 50)
#         dist_metrics = stats_props.get("distribution_metrics", {})
#         normal_count = sum(1 for col_metrics in dist_metrics.values() if col_metrics.get("is_normal", False))
#         total_numeric = len(dist_metrics)
#         distribution_quality = (normal_count / total_numeric * 100) if total_numeric > 0 else 50
#         return (correlation_quality + distribution_quality) / 2
    
#     def _get_quality_grade(self, trust_score: float) -> str:
#         """Convert trust score to quality grade."""
#         if trust_score >= 90: return "A+"
#         if trust_score >= 80: return "A"
#         if trust_score >= 70: return "B"
#         if trust_score >= 60: return "C"
#         if trust_score >= 50: return "D"
#         return "F"

# def compute_sha256(data: bytes) -> str:
#     """Compute SHA256 hash of data."""
#     return hashlib.sha256(data).hexdigest()

# def compute_metadata_hash(signals: Dict[str, Any]) -> str:
#     """Compute hash of metadata signals."""
#     def json_serializer(obj):
#         if isinstance(obj, (bool, np.bool_)):
#             return bool(obj)
#         elif isinstance(obj, (np.integer, np.int64, np.int32)):
#             return int(obj)
#         elif isinstance(obj, (np.floating, np.float64, np.float32)):
#             return float(obj)
#         elif isinstance(obj, (np.ndarray, pd.Series)):
#             return obj.tolist()
#         elif isinstance(obj, pd.DataFrame):
#             return obj.to_dict()
#         elif hasattr(obj, 'isoformat'):
#             return obj.isoformat()
#         elif pd.isna(obj):
#             return None
#         else:
#             return str(obj)
    
#     try:
#         json_str = json.dumps(signals, sort_keys=True, default=json_serializer)
#         return hashlib.sha256(json_str.encode("utf-8")).hexdigest()
#     except Exception as e:
#         logger.error(f"Metadata hash computation failed: {str(e)}")
#         fallback_str = str(signals)
#         return hashlib.sha256(fallback_str.encode("utf-8")).hexdigest()