#!/usr/bin/env python3
"""
Statistics tool based on ARCHITECTURE.md specifications.
"""

from typing import Any, Dict, List, Optional
from pathlib import Path
import pandas as pd
import numpy as np
from utils.exceptions import EddyError
from utils.file_handlers import get_handler

def compute_statistics(file_path: str, columns: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Compute statistical summary for numeric columns.
    
    Args:
        file_path: Path to the data file
        columns: Optional list of specific columns to analyze
    
    Returns:
        Dictionary containing descriptive statistics and correlations
    """
    try:
        # Get appropriate handler and load data
        path = Path(file_path)
        handler = get_handler(path.suffix)
        df = handler.load(file_path)
        
        # Filter columns if specified
        if columns:
            # Validate columns exist
            missing_cols = [col for col in columns if col not in df.columns]
            if missing_cols:
                return {"success": False, "error": f"Columns not found: {missing_cols}"}
            df = df[columns]
        
        # Get numeric columns for analysis
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        
        if not numeric_cols:
            return {"success": False, "error": "No numeric columns found for statistical analysis"}
        
        # Compute descriptive statistics
        desc_stats = df[numeric_cols].describe()
        
        # Compute correlations
        correlations = df[numeric_cols].corr()
        
        stats = {
            "success": True,
            "numeric_columns": numeric_cols,
            "descriptive_stats": {
                col: {
                    "count": int(desc_stats[col]['count']),
                    "mean": float(desc_stats[col]['mean']),
                    "std": float(desc_stats[col]['std']) if not pd.isna(desc_stats[col]['std']) else None,
                    "min": float(desc_stats[col]['min']),
                    "25%": float(desc_stats[col]['25%']),
                    "50%": float(desc_stats[col]['50%']),
                    "75%": float(desc_stats[col]['75%']),
                    "max": float(desc_stats[col]['max']),
                } for col in numeric_cols
            },
            "correlations": {
                f"{col1}_{col2}": float(correlations.loc[col1, col2]) 
                for col1 in numeric_cols for col2 in numeric_cols
                if not pd.isna(correlations.loc[col1, col2])
            }
        }
        
        return stats
        
    except EddyError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {str(e)}"}