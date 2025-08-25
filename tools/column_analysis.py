#!/usr/bin/env python3
"""
Column analysis tool based on ARCHITECTURE.md specifications.
"""

from typing import Any, Dict, List
from pathlib import Path
import pandas as pd
import numpy as np
from utils.exceptions import EddyError
from utils.file_handlers import get_handler

def get_column_summary(file_path: str, column_name: str) -> Dict[str, Any]:
    """
    Get detailed summary for a specific column.
    
    Args:
        file_path: Path to the data file
        column_name: Name of the column to analyze
    
    Returns:
        Dictionary containing detailed column metrics
    """
    try:
        # Get appropriate handler and load data
        path = Path(file_path)
        handler = get_handler(path.suffix)
        df = handler.load(file_path)
        
        # Validate column exists
        if column_name not in df.columns:
            return {"success": False, "error": f"Column '{column_name}' not found in dataset"}
        
        column = df[column_name]
        total_rows = len(df)
        non_null_count = column.notna().sum()
        null_count = column.isnull().sum()
        
        # Basic column info
        column_info = {
            "name": column_name,
            "dtype": str(column.dtype),
            "non_null_count": int(non_null_count),
            "null_count": int(null_count),
            "null_percentage": round(null_count / total_rows * 100, 2) if total_rows > 0 else 0
        }
        
        # Data quality metrics
        data_quality = {
            "completeness": round(non_null_count / total_rows * 100, 2) if total_rows > 0 else 0,
            "unique_values": int(column.nunique()),
            "duplicate_values": int(non_null_count - column.nunique()),
            "cardinality": round(column.nunique() / non_null_count * 100, 2) if non_null_count > 0 else 0
        }
        
        # Type-specific statistics
        statistics = {}
        
        if pd.api.types.is_numeric_dtype(column):
            # Numeric column statistics
            desc = column.describe()
            statistics = {
                "type": "numeric",
                "mean": float(desc['mean']) if not pd.isna(desc['mean']) else None,
                "median": float(desc['50%']) if not pd.isna(desc['50%']) else None,
                "mode": float(column.mode().iloc[0]) if not column.mode().empty else None,
                "std": float(desc['std']) if not pd.isna(desc['std']) else None,
                "min": float(desc['min']) if not pd.isna(desc['min']) else None,
                "max": float(desc['max']) if not pd.isna(desc['max']) else None,
                "q1": float(desc['25%']) if not pd.isna(desc['25%']) else None,
                "q3": float(desc['75%']) if not pd.isna(desc['75%']) else None,
                "range": float(desc['max'] - desc['min']) if not pd.isna(desc['max']) and not pd.isna(desc['min']) else None,
                "skewness": float(column.skew()) if not pd.isna(column.skew()) else None,
                "kurtosis": float(column.kurtosis()) if not pd.isna(column.kurtosis()) else None
            }
            
            # Outlier detection using IQR
            if statistics['q1'] is not None and statistics['q3'] is not None:
                iqr = statistics['q3'] - statistics['q1']
                lower_bound = statistics['q1'] - 1.5 * iqr
                upper_bound = statistics['q3'] + 1.5 * iqr
                outliers = column[(column < lower_bound) | (column > upper_bound)]
                statistics['outliers'] = {
                    "count": int(len(outliers)),
                    "percentage": round(len(outliers) / non_null_count * 100, 2) if non_null_count > 0 else 0
                }
        
        elif pd.api.types.is_datetime64_any_dtype(column):
            # Datetime column statistics
            statistics = {
                "type": "datetime",
                "min_date": str(column.min()) if not pd.isna(column.min()) else None,
                "max_date": str(column.max()) if not pd.isna(column.max()) else None,
                "date_range_days": int((column.max() - column.min()).days) if not pd.isna(column.min()) and not pd.isna(column.max()) else None
            }
            
        elif pd.api.types.is_bool_dtype(column):
            # Boolean column statistics
            value_counts = column.value_counts()
            statistics = {
                "type": "boolean",
                "true_count": int(value_counts.get(True, 0)),
                "false_count": int(value_counts.get(False, 0)),
                "true_percentage": round(value_counts.get(True, 0) / non_null_count * 100, 2) if non_null_count > 0 else 0
            }
            
        else:
            # Text/categorical column statistics
            value_counts = column.value_counts()
            statistics = {
                "type": "categorical",
                "most_frequent": str(value_counts.index[0]) if not value_counts.empty else None,
                "most_frequent_count": int(value_counts.iloc[0]) if not value_counts.empty else 0,
                "least_frequent": str(value_counts.index[-1]) if not value_counts.empty else None,
                "least_frequent_count": int(value_counts.iloc[-1]) if not value_counts.empty else 0,
            }
            
            # Text length statistics if string column
            if column.dtype == 'object':
                text_lengths = column.astype(str).str.len()
                statistics.update({
                    "avg_length": round(float(text_lengths.mean()), 2) if not pd.isna(text_lengths.mean()) else None,
                    "min_length": int(text_lengths.min()) if not pd.isna(text_lengths.min()) else None,
                    "max_length": int(text_lengths.max()) if not pd.isna(text_lengths.max()) else None
                })
        
        # Top values (for all column types)
        top_values = column.value_counts().head(10).to_dict()
        top_values = {str(k): int(v) for k, v in top_values.items()}
        
        summary = {
            "success": True,
            "column_info": column_info,
            "data_quality": data_quality,
            "statistics": statistics,
            "top_values": top_values,
            "recommendations": _generate_recommendations(column, statistics, data_quality)
        }
        
        return summary
        
    except EddyError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"Column analysis error: {str(e)}"}

def _generate_recommendations(column: pd.Series, statistics: Dict, data_quality: Dict) -> List[str]:
    """Generate recommendations based on column analysis"""
    recommendations = []
    
    # Data quality recommendations
    if data_quality['completeness'] < 95:
        recommendations.append(f"Consider handling missing values ({data_quality['null_percentage']:.1f}% missing)")
    
    if data_quality['cardinality'] < 50 and statistics.get('type') == 'categorical':
        recommendations.append("Low cardinality - consider converting to categorical dtype for memory efficiency")
    
    # Type-specific recommendations
    if statistics.get('type') == 'numeric':
        if statistics.get('outliers', {}).get('percentage', 0) > 5:
            recommendations.append("High number of outliers detected - consider outlier treatment")
        
        if abs(statistics.get('skewness', 0)) > 2:
            recommendations.append("Highly skewed distribution - consider data transformation")
    
    elif statistics.get('type') == 'categorical':
        if data_quality['unique_values'] == len(column.dropna()):
            recommendations.append("All values are unique - this might be an identifier column")
    
    return recommendations