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
import numpy as np
from scipy import stats
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import mutual_info_classif, mutual_info_regression
import io
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Tuple, Optional
import hashlib
import chardet
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.tools.tools import add_constant
from scipy.stats import entropy as scipy_entropy
from statsmodels.stats.diagnostic import het_breuschpagan
from sklearn.covariance import EllipticEnvelope
from scipy.stats import anderson

logger = logging.getLogger("datatrust")
logging.basicConfig(level=logging.INFO)

class AdvancedDataQualityAnalyzer:
    """Advanced data quality analyzer for assessing dataset integrity and quality for Polkadot applications."""
    
    def __init__(self):
        self.quality_metrics = {}
        self.supported_formats = {
            'csv': {'delimiter': ',', 'extensions': ['.csv']},
            'tsv': {'delimiter': '\t', 'extensions': ['.tsv', '.tab']},
            'txt': {'delimiter': None, 'extensions': ['.txt']},
            'json': {'delimiter': None, 'extensions': ['.json', '.jsonl']},
            'excel': {'delimiter': None, 'extensions': ['.xlsx', '.xls']}
        }
    
    def detect_file_format(self, filename: str, content: bytes) -> str:
        """Auto-detect file format based on extension or content analysis.
        
        Args:
            filename: Name of the file.
            content: Raw byte content of the file.
            
        Returns:
            Detected file format (csv, tsv, txt, json, excel).
        """
        filename_lower = filename.lower()
        
        for format_name, config in self.supported_formats.items():
            for ext in config['extensions']:
                if filename_lower.endswith(ext):
                    return format_name
        
        if filename_lower.endswith('.txt'):
            try:
                sample_text = content[:4096].decode('utf-8', errors='ignore')
                lines = sample_text.split('\n')[:10]
                if len(lines) > 1:
                    comma_count = lines[0].count(',')
                    tab_count = lines[0].count('\t')
                    if tab_count > comma_count and tab_count > 0:
                        return 'tsv'
                    elif comma_count > 0:
                        return 'csv'
            except Exception as e:
                logger.warning(f"Text file format detection failed: {str(e)}")
        return 'txt'
    
    def decode_content(self, content: bytes) -> str:
        """Auto-detect encoding and decode content to string.
        
        Args:
            content: Raw byte content of the file.
            
        Returns:
            Decoded string content.
        """
        try:
            return content.decode('utf-8')
        except UnicodeDecodeError:
            try:
                encoding = chardet.detect(content)['encoding']
                if encoding:
                    return content.decode(encoding)
                return content.decode('utf-8', errors='replace')
            except Exception as e:
                logger.error(f"Content decoding failed: {str(e)}")
                return content.decode('utf-8', errors='replace')
    
    def parse_content(self, content: str, filename: str, format_type: str) -> pd.DataFrame:
        """Parse content into a pandas DataFrame based on detected format.
        
        Args:
            content: Decoded file content.
            filename: Name of the file.
            format_type: Detected file format.
            
        Returns:
            Parsed pandas DataFrame.
            
        Raises:
            ValueError: If parsing fails.
        """
        try:
            if format_type == 'csv':
                return pd.read_csv(io.StringIO(content), low_memory=False)
            elif format_type == 'tsv':
                return pd.read_csv(io.StringIO(content), delimiter='\t', low_memory=False)
            elif format_type == 'json':
                try:
                    return pd.read_json(io.StringIO(content))
                except:
                    lines = [json.loads(line) for line in content.strip().split('\n') if line.strip()]
                    return pd.DataFrame(lines)
            elif format_type == 'excel':
                return pd.read_excel(io.BytesIO(content.encode('utf-8') if isinstance(content, str) else content))
            else:
                sample_lines = content.split('\n')[:5]
                if len(sample_lines) > 1:
                    first_line = sample_lines[0]
                    delimiters = [',', '\t', ';', '|']
                    delimiter_counts = {delim: first_line.count(delim) for delim in delimiters}
                    best_delimiter = max(delimiter_counts, key=delimiter_counts.get)
                    if delimiter_counts[best_delimiter] > 0:
                        return pd.read_csv(io.StringIO(content), delimiter=best_delimiter, low_memory=False)
                return pd.DataFrame({'text_content': content.split('\n')})
        except Exception as e:
            logger.error(f"Error parsing {format_type} file: {str(e)}")
            raise ValueError(f"Failed to parse {format_type} file: {str(e)}")
    
    def compute_comprehensive_signals(self, data: bytes, filename: str) -> Dict[str, Any]:
        """Perform advanced data quality and anomaly detection with multi-format support.
        
        Args:
            data: Raw byte content of the file.
            filename: Name of the file.
            
        Returns:
            Dictionary containing comprehensive quality signals.
        """
        try:
            start_time = datetime.now()
            
            format_type = self.detect_file_format(filename, data)
            decoded_content = self.decode_content(data)
            df = self.parse_content(decoded_content, filename, format_type)
            
            if df.empty:
                return {"error": "Empty dataset", "trust_score": 0}
            
            signals = {
                "file_info": {
                    "filename": filename,
                    "format": format_type,
                    "size_bytes": len(data),
                    "encoding": chardet.detect(data)['encoding'] if len(data) > 0 else 'unknown'
                },
                "basic_stats": self._compute_basic_stats(df),
                "data_quality": self._compute_data_quality_metrics(df),
                "anomaly_detection": self._detect_anomalies(df),
                "statistical_properties": self._statistical_analysis(df),
                "temporal_analysis": self._temporal_analysis(df),
                "feature_analysis": self._feature_analysis(df),
                "data_freshness": self._compute_freshness_score(),
                "processing_time_ms": (datetime.now() - start_time).total_seconds() * 1000
            }
            
            signals["trust_score"] = self._compute_trust_score(signals)
            signals["quality_grade"] = self._get_quality_grade(signals["trust_score"])
            signals["data_category"] = self._infer_data_category(signals)
            
            return signals
            
        except Exception as e:
            logger.error(f"Quality analysis error: {str(e)}")
            return {"error": str(e), "trust_score": 0}
    
    def _compute_basic_stats(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Compute comprehensive statistical overview of the dataset.
        
        Args:
            df: Input pandas DataFrame.
            
        Returns:
            Dictionary of basic statistics.
        """
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        datetime_cols = df.select_dtypes(include=['datetime64']).columns
        
        column_types = {}
        for col in df.columns:
            col_data = df[col].dropna()
            if len(col_data) == 0:
                column_types[col] = "empty"
                continue
                
            dtype = str(df[col].dtype)
            if dtype == 'object':
                try:
                    pd.to_numeric(col_data)
                    column_types[col] = "numeric_string"
                except:
                    try:
                        pd.to_datetime(col_data)
                        column_types[col] = "datetime_string"
                    except:
                        unique_vals = col_data.unique()
                        if len(unique_vals) <= 2 and all(str(val).lower() in ['true', 'false', '0', '1', 'yes', 'no'] for val in unique_vals):
                            column_types[col] = "boolean_string"
                        else:
                            column_types[col] = "categorical"
            else:
                column_types[col] = dtype
        
        return {
            "row_count": len(df),
            "column_count": len(df.columns),
            "numeric_columns": len(numeric_cols),
            "categorical_columns": len(categorical_cols),
            "datetime_columns": len(datetime_cols),
            "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1024**2, 2),
            "data_density": self._compute_data_density(df),
            "column_names": list(df.columns),
            "data_types": {col: str(dtype) for col, dtype in df.dtypes.items()},
            "advanced_types": column_types
        }
    
    def _compute_data_density(self, df: pd.DataFrame) -> float:
        """Compute data density (non-null percentage).
        
        Args:
            df: Input pandas DataFrame.
            
        Returns:
            Percentage of non-null cells.
        """
        total_cells = df.shape[0] * df.shape[1]
        if total_cells == 0:
            return 0.0
        non_null_count = total_cells - df.isnull().sum().sum()
        return round((non_null_count / total_cells) * 100, 2)
    
    def _compute_data_quality_metrics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Advanced data quality assessment with robust metrics.
        
        Args:
            df: Input pandas DataFrame.
            
        Returns:
            Dictionary of data quality metrics.
        """
        total_cells = df.shape[0] * df.shape[1]
        null_count = df.isnull().sum().sum()
        duplicate_rows = df.duplicated().sum()
        
        column_quality = {}
        for col in df.columns:
            col_data = df[col]
            unique_count = col_data.nunique()
            null_percentage = (col_data.isnull().sum() / len(df)) * 100
            
            column_quality[col] = {
                "null_percentage": round(null_percentage, 2),
                "unique_ratio": round(unique_count / len(df), 4) if len(df) > 0 else 0,
                "data_type": str(col_data.dtype),
                "entropy": self._compute_entropy(col_data) if col_data.dtype == 'object' else None,
                "value_distribution": self._compute_value_distribution(col_data),
                "sample_values": list(col_data.dropna().head(5).astype(str)) if len(col_data) > 0 else [],
                "quality_flags": self._get_quality_flags(col_data, null_percentage, unique_count)
            }
        
        return {
            "completeness_score": round(((total_cells - null_count) / total_cells) * 100, 2) if total_cells > 0 else 0,
            "null_percentage": round((null_count / total_cells) * 100, 2) if total_cells > 0 else 100,
            "duplicate_percentage": round((duplicate_rows / len(df)) * 100, 2) if len(df) > 0 else 0,
            "column_quality": column_quality,
            "schema_consistency": self._check_schema_consistency(df),
            "pattern_consistency": self._check_pattern_consistency(df),
            "robustness_score": self._compute_robustness_score(df)
        }
    
    def _get_quality_flags(self, col_data: pd.Series, null_percentage: float, unique_count: int) -> List[str]:
        """Get quality flags for a column based on its characteristics.
        
        Args:
            col_data: Pandas Series for the column.
            null_percentage: Percentage of null values.
            unique_count: Number of unique values.
            
        Returns:
            List of quality issue flags.
        """
        flags = []
        
        if null_percentage > 50:
            flags.append("HIGH_NULL_PERCENTAGE")
        if null_percentage > 90:
            flags.append("CRITICAL_NULL_PERCENTAGE")
        
        if unique_count == 1:
            flags.append("CONSTANT_COLUMN")
        elif unique_count == len(col_data):
            flags.append("ALL_UNIQUE_VALUES")
        
        if col_data.dtype == 'object' and len(col_data) > 0:
            type_counts = col_data.apply(type).value_counts()
            if len(type_counts) > 1:
                flags.append("MIXED_DATA_TYPES")
        
        return flags
    
    def _compute_value_distribution(self, col_data: pd.Series) -> Dict[str, Any]:
        """Compute value distribution metrics for a column.
        
        Args:
            col_data: Pandas Series for the column.
            
        Returns:
            Dictionary of distribution metrics.
        """
        if len(col_data.dropna()) == 0:
            return {}
        
        value_counts = col_data.value_counts()
        top_values = value_counts.head(5).to_dict()
        
        return {
            "top_values": {str(k): int(v) for k, v in top_values.items()},
            "value_count": len(value_counts),
            "most_frequent": str(value_counts.index[0]) if len(value_counts) > 0 else None,
            "least_frequent": str(value_counts.index[-1]) if len(value_counts) > 0 else None
        }
    
    def _compute_entropy(self, data: pd.Series) -> float:
        """Compute entropy for categorical data.
        
        Args:
            data: Pandas Series of categorical data.
            
        Returns:
            Entropy value.
        """
        value_counts = data.value_counts(normalize=True)
        entropy = scipy_entropy(value_counts, base=2)
        return round(entropy, 4)
    
    def _check_schema_consistency(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Check schema consistency across dataset.
        
        Args:
            df: Input pandas DataFrame.
            
        Returns:
            Dictionary with consistency score and issues.
        """
        consistency_issues = []
        
        for col in df.columns:
            if df[col].dtype == 'object':
                numeric_count = pd.to_numeric(df[col], errors='coerce').notna().sum()
                if 0 < numeric_count < len(df):
                    consistency_issues.append(f"Mixed numeric/text in '{col}'")
                
                sample_values = df[col].dropna().head(100)
                if len(sample_values) > 0:
                    lengths = sample_values.astype(str).str.len()
                    if lengths.std() > lengths.mean() * 0.5:
                        consistency_issues.append(f"Inconsistent formatting in '{col}'")
        
        return {
            "score": max(0, 100 - (len(consistency_issues) * 10)),
            "issues": consistency_issues,
            "is_consistent": len(consistency_issues) == 0
        }
    
    def _check_pattern_consistency(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Check pattern consistency in text columns.
        
        Args:
            df: Input pandas DataFrame.
            
        Returns:
            Dictionary with pattern consistency score and issues.
        """
        pattern_issues = []
        
        for col in df.select_dtypes(include=['object']).columns:
            sample_data = df[col].dropna().head(100)
            if len(sample_data) < 2:
                continue
                
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            email_count = sample_data.str.contains(email_pattern, na=False).sum()
            if 0 < email_count < len(sample_data):
                pattern_issues.append(f"Mixed email/non-email in '{col}'")
        
        return {
            "score": max(0, 100 - (len(pattern_issues) * 15)),
            "issues": pattern_issues
        }
    
    def _compute_robustness_score(self, df: pd.DataFrame) -> float:
        """Compute robustness score using statistical tests (e.g., Breusch-Pagan).
        
        Args:
            df: Input pandas DataFrame.
            
        Returns:
            Robustness score (0-100).
        """
        numeric_df = df.select_dtypes(include=[np.number])
        if numeric_df.empty or len(numeric_df) < 10:
            return 50.0
        
        robustness = 100.0
        for col in numeric_df.columns:
            col_data = numeric_df[col].dropna()
            if len(col_data) < 10:
                continue
            try:
                X = add_constant(np.arange(len(col_data)))
                _, p_value, _, _ = het_breuschpagan(col_data, X)
                if p_value < 0.05:
                    robustness -= 10  # Penalize for heteroskedasticity
            except:
                continue
        return max(0, min(100, robustness))
    
    def _detect_anomalies(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Advanced anomaly detection using multiple robust methods.
        
        Args:
            df: Input pandas DataFrame.
            
        Returns:
            Dictionary of anomaly detection results.
        """
        numeric_df = df.select_dtypes(include=[np.number])
        
        if numeric_df.empty or len(numeric_df) < 10:
            return {
                "anomaly_score": 0,
                "anomalies_detected": 0,
                "statistical_outliers": 0,
                "anomaly_methods_used": ["insufficient_data"]
            }
        
        try:
            numeric_clean = numeric_df.fillna(numeric_df.median())
            
            # Method 1: Isolation Forest
            iso_forest = IsolationForest(contamination=0.1, random_state=42)
            iso_scores = iso_forest.fit_predict(numeric_clean)
            iso_anomaly_count = (iso_scores == -1).sum()
            
            # Method 2: Robust Covariance (Elliptic Envelope)
            robust_cov = EllipticEnvelope(contamination=0.1, random_state=42)
            robust_scores = robust_cov.fit_predict(numeric_clean)
            robust_anomaly_count = (robust_scores == -1).sum()
            
            # Method 3: Statistical outliers (Z-score with robust scaling)
            scaler = StandardScaler()
            scaled_data = scaler.fit_transform(numeric_clean)
            z_scores = np.abs(stats.zscore(scaled_data, nan_policy='omit'))
            statistical_outliers = (z_scores > 3).sum()
            
            # Combine anomaly scores
            anomaly_score = round(max((iso_anomaly_count / len(df)) * 100, (robust_anomaly_count / len(df)) * 100), 2)
            
            return {
                "anomaly_score": anomaly_score,
                "anomalies_detected": int(max(iso_anomaly_count, robust_anomaly_count)),
                "statistical_outliers": int(statistical_outliers),
                "anomaly_methods_used": ["isolation_forest", "robust_covariance", "z_score"],
                "risk_level": "HIGH" if anomaly_score > 20 else "MEDIUM" if anomaly_score > 5 else "LOW"
            }
        except Exception as e:
            logger.warning(f"Anomaly detection failed: {e}")
            return {"anomaly_score": 0, "anomalies_detected": 0, "error": str(e)}
    
    def _feature_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Advanced feature analysis for numeric columns.
        
        Args:
            df: Input pandas DataFrame.
            
        Returns:
            Dictionary of feature analysis results.
        """
        numeric_df = df.select_dtypes(include=[np.number])
        
        if numeric_df.empty:
            return {"message": "No numeric columns for feature analysis"}
        
        try:
            correlation_matrix = numeric_df.corr()
            
            if len(numeric_df) > 10 and numeric_df.shape[1] > 1:
                target_col = numeric_df.columns[0]
                X = numeric_df.drop(columns=[target_col])
                y = numeric_df[target_col]
                
                if len(X.columns) > 0:
                    mi_scores = mutual_info_regression(X, y, random_state=42)
                    feature_importance = dict(zip(X.columns, mi_scores))
                else:
                    feature_importance = {}
            else:
                feature_importance = {}
            
            return {
                "correlation_matrix": correlation_matrix.to_dict(),
                "feature_importance": feature_importance,
                "highly_correlated_pairs": self._find_high_correlations(correlation_matrix)
            }
        except Exception as e:
            return {"error": f"Feature analysis failed: {str(e)}"}
    
    def _find_high_correlations(self, corr_matrix: pd.DataFrame, threshold: float = 0.8) -> List[Dict]:
        """Find highly correlated feature pairs.
        
        Args:
            corr_matrix: Correlation matrix of numeric columns.
            threshold: Correlation threshold for identifying pairs.
            
        Returns:
            List of highly correlated feature pairs.
        """
        high_corr_pairs = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i + 1, len(corr_matrix.columns)):
                if abs(corr_matrix.iloc[i, j]) > threshold:
                    high_corr_pairs.append({
                        "feature1": corr_matrix.columns[i],
                        "feature2": corr_matrix.columns[j],
                        "correlation": round(corr_matrix.iloc[i, j], 3)
                    })
        return high_corr_pairs
    
    def _statistical_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Comprehensive statistical analysis of numeric columns.
        
        Args:
            df: Input pandas DataFrame.
            
        Returns:
            Dictionary of statistical properties.
        """
        numeric_df = df.select_dtypes(include=[np.number])
        
        if numeric_df.empty:
            return {"message": "No numeric columns for statistical analysis"}
        
        try:
            correlation_matrix = numeric_df.corr()
            correlation_strength = self._compute_correlation_strength(correlation_matrix)
            distribution_metrics = self._distribution_analysis(numeric_df)
            multicollinearity = self._detect_multicollinearity(numeric_df)
            
            return {
                "correlation_strength": correlation_strength,
                "distribution_metrics": distribution_metrics,
                "multicollinearity": multicollinearity,
                "stationarity": self._check_stationarity(numeric_df) if len(df) > 30 else {"message": "Insufficient data for stationarity test"}
            }
        except Exception as e:
            return {"error": f"Statistical analysis failed: {str(e)}"}
    
    def _compute_correlation_strength(self, corr_matrix: pd.DataFrame) -> Dict[str, Any]:
        """Analyze correlation strength in the dataset.
        
        Args:
            corr_matrix: Correlation matrix of numeric columns.
            
        Returns:
            Dictionary with correlation strength metrics.
        """
        if corr_matrix.empty:
            return {"score": 0, "level": "LOW"}
        
        corr_values = corr_matrix.abs().values
        np.fill_diagonal(corr_values, np.nan)
        strong_correlations = np.nansum(corr_values > 0.7)
        total_possible = (corr_matrix.shape[0] * (corr_matrix.shape[0] - 1))
        
        if total_possible == 0:
            return {"score": 0, "level": "LOW"}
        
        correlation_density = strong_correlations / total_possible
        
        return {
            "score": round(correlation_density * 100, 2),
            "level": "HIGH" if correlation_density > 0.3 else "MEDIUM" if correlation_density > 0.1 else "LOW",
            "strong_correlation_pairs": int(strong_correlations)
        }
    
    def _distribution_analysis(self, numeric_df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze distribution characteristics of numeric columns.
        
        Args:
            numeric_df: DataFrame with numeric columns.
            
        Returns:
            Dictionary of distribution metrics.
        """
        distribution_info = {}
        
        for col in numeric_df.columns:
            col_data = numeric_df[col].dropna()
            if len(col_data) < 2:
                continue
                
            skewness = stats.skew(col_data)
            kurt = stats.kurtosis(col_data)
            
            distribution_info[col] = {
                "skewness": round(skewness, 4),
                "kurtosis": round(kurt, 4),
                "is_normal": self._is_normal_distribution(col_data),
                "mean": round(col_data.mean(), 4),
                "std": round(col_data.std(), 4),
                "cv": round(col_data.std() / col_data.mean(), 4) if col_data.mean() != 0 else float('inf'),
                "iqr": round(col_data.quantile(0.75) - col_data.quantile(0.25), 4)
            }
        
        return distribution_info
    
    def _is_normal_distribution(self, data: pd.Series, alpha: float = 0.05) -> bool:
        """Check if data follows normal distribution using Anderson-Darling test.
        
        Args:
            data: Pandas Series of data.
            alpha: Significance level for the test.
            
        Returns:
            Boolean indicating normality.
        """
        if len(data) < 3 or len(data) > 5000:
            return False
        
        try:
            result = anderson(data)
            return result.statistic < result.critical_values[2]  # 5% significance level
        except:
            return False
    
    def _detect_multicollinearity(self, numeric_df: pd.DataFrame) -> Dict[str, Any]:
        """Detect multicollinearity using Variance Inflation Factor (VIF).
        
        Args:
            numeric_df: DataFrame with numeric columns.
            
        Returns:
            Dictionary of VIF scores and multicollinearity flags.
        """
        try:
            numeric_clean = numeric_df.loc[:, numeric_df.std() > 0]
            if numeric_clean.empty or numeric_clean.shape[1] < 2:
                return {"message": "Insufficient data for VIF calculation"}
            
            X = add_constant(numeric_clean)
            vif_data = {}
            
            for i, col in enumerate(X.columns):
                if col == 'const':
                    continue
                vif = variance_inflation_factor(X.values, i)
                vif_data[col] = round(vif, 2)
            
            high_vif_count = sum(1 for vif in vif_data.values() if vif > 10)
            
            return {
                "vif_scores": vif_data,
                "high_vif_count": high_vif_count,
                "has_multicollinearity": high_vif_count > 0
            }
        except Exception as e:
            return {"error": f"VIF calculation failed: {str(e)}"}
    
    def _check_stationarity(self, numeric_df: pd.DataFrame) -> Dict[str, Any]:
        """Check stationarity using Augmented Dickey-Fuller test.
        
        Args:
            numeric_df: DataFrame with numeric columns.
            
        Returns:
            Dictionary of stationarity test results.
        """
        stationarity_results = {}
        
        for col in numeric_df.columns:
            col_data = numeric_df[col].dropna()
            if len(col_data) < 50:
                continue
                
            try:
                result = stats.adfuller(col_data)
                p_value = result[1]
                stationarity_results[col] = {
                    "p_value": round(p_value, 4),
                    "is_stationary": p_value < 0.05,
                    "test_statistic": round(result[0], 4)
                }
            except:
                stationarity_results[col] = {"error": "ADF test failed"}
        
        return stationarity_results
    
    def _temporal_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze temporal patterns if date columns exist.
        
        Args:
            df: Input pandas DataFrame.
            
        Returns:
            Dictionary of temporal analysis results.
        """
        date_columns = []
        
        for col in df.columns:
            if df[col].dtype == 'object':
                try:
                    pd.to_datetime(df[col], errors='raise')
                    date_columns.append(col)
                except:
                    continue
            elif 'datetime' in str(df[col].dtype):
                date_columns.append(col)
        
        if not date_columns:
            return {"has_temporal_data": False}
        
        temporal_metrics = {}
        for date_col in date_columns[:1]:
            try:
                dates = pd.to_datetime(df[date_col], errors='coerce')
                valid_dates = dates.dropna()
                
                if len(valid_dates) < 2:
                    continue
                
                temporal_metrics = {
                    "has_temporal_data": True,
                    "date_range": {
                        "start": valid_dates.min().isoformat(),
                        "end": valid_dates.max().isoformat(),
                        "days_span": (valid_dates.max() - valid_dates.min()).days
                    },
                    "freshness_score": self._compute_temporal_freshness(valid_dates),
                    "temporal_coverage": round((len(valid_dates) / len(df)) * 100, 2),
                    "temporal_gaps": self._analyze_temporal_gaps(valid_dates)
                }
                break
            except Exception as e:
                logger.warning(f"Temporal analysis failed for {date_col}: {e}")
        
        return temporal_metrics if temporal_metrics else {"has_temporal_data": False}
    
    def _analyze_temporal_gaps(self, dates: pd.Series) -> Dict[str, Any]:
        """Analyze gaps in temporal data.
        
        Args:
            dates: Pandas Series of datetime values.
            
        Returns:
            Dictionary of temporal gap metrics.
        """
        sorted_dates = dates.sort_values()
        time_diffs = sorted_dates.diff().dropna()
        
        if len(time_diffs) == 0:
            return {}
        
        return {
            "avg_gap_hours": round(time_diffs.mean().total_seconds() / 3600, 2),
            "max_gap_hours": round(time_diffs.max().total_seconds() / 3600, 2),
            "min_gap_hours": round(time_diffs.min().total_seconds() / 3600, 2),
            "gap_std_hours": round(time_diffs.std().total_seconds() / 3600, 2)
        }
    
    def _compute_temporal_freshness(self, dates: pd.Series) -> float:
        """Compute data freshness based on how recent the data is.
        
        Args:
            dates: Pandas Series of datetime values.
            
        Returns:
            Freshness score (0-100).
        """
        if dates.empty:
            return 0.0
        
        latest_date = dates.max()
        days_since_latest = (datetime.now() - latest_date).days
        
        if days_since_latest <= 1:
            return 100.0
        elif days_since_latest <= 7:
            return 80.0
        elif days_since_latest <= 30:
            return 60.0
        elif days_since_latest <= 90:
            return 40.0
        else:
            return 20.0
    
    def _compute_freshness_score(self) -> float:
        """Compute general data freshness score (default).
        
        Returns:
            Default freshness score.
        """
        return 85.0
    
    def _infer_data_category(self, signals: Dict[str, Any]) -> str:
        """Infer data category based on analysis results.
        
        Args:
            signals: Dictionary of analysis signals.
            
        Returns:
            Inferred data category.
        """
        basic_stats = signals.get("basic_stats", {})
        column_names = [name.lower() for name in basic_stats.get("column_names", [])]
        column_names_str = ' '.join(column_names)
        
        financial_keywords = ['price', 'amount', 'transaction', 'currency', 'balance', 'revenue', 'profit', 'loss']
        if any(keyword in column_names_str for keyword in financial_keywords):
            return "financial"
        
        health_keywords = ['patient', 'medical', 'diagnosis', 'treatment', 'hospital', 'health', 'symptom']
        if any(keyword in column_names_str for keyword in health_keywords):
            return "healthcare"
        
        ecommerce_keywords = ['customer', 'order', 'product', 'sales', 'inventory', 'cart', 'purchase']
        if any(keyword in column_names_str for keyword in ecommerce_keywords):
            return "ecommerce"
        
        iot_keywords = ['sensor', 'reading', 'timestamp', 'device', 'measurement', 'temperature', 'pressure']
        if any(keyword in column_names_str for keyword in iot_keywords):
            return "iot"
        
        social_keywords = ['user', 'post', 'like', 'comment', 'follower', 'engagement']
        if any(keyword in column_names_str for keyword in social_keywords):
            return "social_media"
        
        return "general"
    
    def _compute_trust_score(self, signals: Dict[str, Any]) -> float:
        """Compute overall trust score (0-100) using weighted factors.
        
        Args:
            signals: Dictionary of analysis signals.
            
        Returns:
            Trust score (0-100).
        """
        weights = {
            'completeness': 0.25,
            'anomaly_free': 0.25,
            'consistency': 0.20,
            'freshness': 0.15,
            'statistical_quality': 0.15
        }
        
        completeness = signals["data_quality"]["completeness_score"]
        anomaly_free = max(0, 100 - signals["anomaly_detection"]["anomaly_score"])
        consistency = signals["data_quality"]["schema_consistency"]["score"]
        freshness = signals.get("temporal_analysis", {}).get("freshness_score", 80)
        statistical_quality = self._compute_statistical_quality(signals)
        
        scores = {
            'completeness': completeness,
            'anomaly_free': anomaly_free,
            'consistency': consistency,
            'freshness': freshness,
            'statistical_quality': statistical_quality
        }
        
        trust_score = sum(scores[factor] * weight for factor, weight in weights.items())
        return max(0, min(100, round(trust_score, 2)))
    
    def _compute_statistical_quality(self, signals: Dict[str, Any]) -> float:
        """Compute statistical quality score based on correlation and distribution.
        
        Args:
            signals: Dictionary of analysis signals.
            
        Returns:
            Statistical quality score (0-100).
        """
        stats_props = signals["statistical_properties"]
        
        if "error" in stats_props:
            return 50.0
        
        correlation_score = stats_props.get("correlation_strength", {}).get("score", 0)
        correlation_quality = 100 - abs(correlation_score - 50)
        
        dist_metrics = stats_props.get("distribution_metrics", {})
        normal_count = sum(1 for col_metrics in dist_metrics.values() 
                          if col_metrics.get("is_normal", False))
        total_numeric = len(dist_metrics)
        
        distribution_quality = (normal_count / total_numeric * 100) if total_numeric > 0 else 50
        
        return (correlation_quality + distribution_quality) / 2
    
    def _get_quality_grade(self, trust_score: float) -> str:
        """Convert trust score to quality grade.
        
        Args:
            trust_score: Trust score (0-100).
            
        Returns:
            Quality grade (A+, A, B, C, D, F).
        """
        if trust_score >= 90: return "A+"
        if trust_score >= 80: return "A"
        if trust_score >= 70: return "B"
        if trust_score >= 60: return "C"
        if trust_score >= 50: return "D"
        return "F"

def compute_sha256(data: bytes) -> str:
    """Compute SHA256 hash of data.
    
    Args:
        data: Raw byte content.
        
    Returns:
        SHA256 hash as hexadecimal string.
    """
    return hashlib.sha256(data).hexdigest()

def compute_metadata_hash(signals: Dict[str, Any]) -> str:
    """Compute hash of metadata signals with proper JSON serialization.
    
    Args:
        signals: Dictionary of analysis signals.
        
    Returns:
        SHA256 hash of serialized signals.
    """
    def json_serializer(obj):
        """Custom JSON serializer for non-serializable objects."""
        if isinstance(obj, (bool, np.bool_)):
            return bool(obj)
        elif isinstance(obj, (np.integer, np.int64)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float64)):
            return float(obj)
        elif isinstance(obj, (np.ndarray, pd.Series)):
            return obj.tolist()
        elif isinstance(obj, pd.DataFrame):
            return obj.to_dict()
        elif hasattr(obj, 'isoformat'):
            return obj.isoformat()
        else:
            raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")
    
    try:
        json_str = json.dumps(signals, sort_keys=True, default=json_serializer)
        return hashlib.sha256(json_str.encode("utf-8")).hexdigest()
    except Exception as e:
        logger.error(f"Metadata hash computation failed: {str(e)}")
        fallback_str = str(signals)
        return hashlib.sha256(fallback_str.encode("utf-8")).hexdigest()