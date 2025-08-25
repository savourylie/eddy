#!/usr/bin/env python3
"""
Quality analysis tool based on ARCHITECTURE.md specifications.
"""

from typing import Any, Dict
from utils.exceptions import EddyError
from utils.file_handlers import get_handler
from pathlib import Path

def analyze_data_quality(file_path: str) -> Dict[str, Any]:
    """
    Perform comprehensive data quality analysis.
    
    Args:
        file_path: Path to the data file
    
    Returns:
        Dictionary containing data quality metrics
    """
    try:
        # Get appropriate handler and load data
        path = Path(file_path)
        handler = get_handler(path.suffix)
        df = handler.load(file_path)
        
        missing_data = df.isnull().sum()
        total_rows = len(df)
        
        quality_report = {
            "success": True,
            "overview": {
                "total_rows": total_rows,
                "total_columns": len(df.columns),
                "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2),
                "duplicate_rows": df.duplicated().sum(),
                "duplicate_percentage": round(df.duplicated().sum() / total_rows * 100, 2),
            },
            "missing_data": {
                "columns_with_missing": missing_data[missing_data > 0].index.tolist(),
                "missing_counts": missing_data[missing_data > 0].to_dict(),
                "missing_percentages": {
                    col: round(count / total_rows * 100, 2)
                    for col, count in missing_data[missing_data > 0].items()
                },
                "complete_rows": total_rows - df.isnull().any(axis=1).sum(),
            },
            "data_types": {
                "numeric": df.select_dtypes(include=['number']).columns.tolist(),
                "categorical": df.select_dtypes(include=['object']).columns.tolist(),
                "datetime": df.select_dtypes(include=['datetime']).columns.tolist(),
                "boolean": df.select_dtypes(include=['bool']).columns.tolist(),
            }
        }
        
        return quality_report
        
    except EddyError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {str(e)}"}