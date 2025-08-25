#!/usr/bin/env python3
"""
Type inference tool based on ARCHITECTURE.md specifications.
"""

from typing import Any, Dict
from pathlib import Path
import pandas as pd
import numpy as np
from utils.exceptions import EddyError
from utils.file_handlers import get_handler

def infer_data_types(file_path: str) -> Dict[str, Any]:
    """
    Analyze and suggest optimal data types for columns.
    
    Args:
        file_path: Path to the data file
    
    Returns:
        Dictionary containing current types, recommended types, and optimizations
    """
    try:
        # Get appropriate handler and load data
        path = Path(file_path)
        handler = get_handler(path.suffix)
        df = handler.load(file_path)
        
        current_types = {col: str(dtype) for col, dtype in df.dtypes.items()}
        recommended_types = {}
        optimizations = []
        
        for col in df.columns:
            current_type = str(df[col].dtype)
            recommended_type = current_type
            optimization_reason = None
            
            # Skip if column is all null
            if df[col].isnull().all():
                recommended_type = current_type
                optimization_reason = "All values are null"
            
            # Numeric optimizations
            elif df[col].dtype in ['int64']:
                # Check if can be downcasted to smaller int
                if df[col].min() >= 0 and df[col].max() <= 255:
                    recommended_type = 'uint8'
                    optimization_reason = "Can downcast to uint8"
                elif df[col].min() >= -128 and df[col].max() <= 127:
                    recommended_type = 'int8'
                    optimization_reason = "Can downcast to int8"
                elif df[col].min() >= -32768 and df[col].max() <= 32767:
                    recommended_type = 'int16'
                    optimization_reason = "Can downcast to int16"
                elif df[col].min() >= -2147483648 and df[col].max() <= 2147483647:
                    recommended_type = 'int32'
                    optimization_reason = "Can downcast to int32"
                    
            elif df[col].dtype in ['float64']:
                # Check if can be downcasted to float32
                if df[col].notna().all() and abs(df[col]).max() < 3.4e38:
                    recommended_type = 'float32'
                    optimization_reason = "Can downcast to float32"
                    
            # String to category optimization
            elif df[col].dtype == 'object':
                unique_ratio = df[col].nunique() / len(df)
                if unique_ratio < 0.5 and df[col].nunique() < 100:
                    recommended_type = 'category'
                    optimization_reason = f"Low cardinality ({df[col].nunique()} unique values)"
                
                # Try to detect datetime
                try:
                    pd.to_datetime(df[col].dropna().head(10))
                    recommended_type = 'datetime64[ns]'
                    optimization_reason = "Appears to contain datetime values"
                except:
                    pass
                    
            # Boolean detection in object columns
            elif df[col].dtype == 'object':
                unique_values = set(df[col].dropna().str.lower())
                if unique_values.issubset({'true', 'false', '1', '0', 'yes', 'no', 'y', 'n'}):
                    recommended_type = 'bool'
                    optimization_reason = "Contains boolean-like values"
            
            recommended_types[col] = recommended_type
            
            if recommended_type != current_type and optimization_reason:
                optimizations.append({
                    "column": col,
                    "current_type": current_type,
                    "recommended_type": recommended_type,
                    "reason": optimization_reason,
                    "memory_savings": _estimate_memory_savings(df[col], current_type, recommended_type)
                })
        
        return {
            "success": True,
            "current_types": current_types,
            "recommended_types": recommended_types,
            "optimizations": optimizations,
            "summary": {
                "total_columns": len(df.columns),
                "optimizable_columns": len(optimizations),
                "potential_memory_savings_mb": round(sum(opt["memory_savings"] for opt in optimizations) / 1024 / 1024, 2)
            }
        }
        
    except EddyError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {str(e)}"}

def _estimate_memory_savings(series: pd.Series, current_type: str, recommended_type: str) -> float:
    """Estimate memory savings in bytes for type conversion"""
    current_size = series.memory_usage(deep=True)
    
    # Simple estimates based on typical type sizes
    type_sizes = {
        'int64': 8, 'int32': 4, 'int16': 2, 'int8': 1,
        'uint64': 8, 'uint32': 4, 'uint16': 2, 'uint8': 1,
        'float64': 8, 'float32': 4,
        'bool': 1,
        'category': 1,  # Simplified estimate
        'datetime64[ns]': 8
    }
    
    if recommended_type in type_sizes:
        estimated_new_size = len(series) * type_sizes[recommended_type]
        return max(0, current_size - estimated_new_size)
    
    return 0