#!/usr/bin/env python3
"""
Simple CSV info tool - returns basic shape information.
"""

from typing import Dict, Any
import pandas as pd
from pathlib import Path
from utils.exceptions import EddyError, FileNotFoundError, UnsupportedFormatError

def get_csv_info(file_path: str) -> Dict[str, Any]:
    """
    Get basic information about a CSV file (rows and columns count).
    
    Args:
        file_path: Path to the CSV file
        
    Returns:
        Dictionary with rows, columns, and basic file info
    """
    try:
        # Validate file exists and is CSV
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if path.suffix.lower() != '.csv':
            raise UnsupportedFormatError(f"File must be CSV format, got: {path.suffix}")
        
        # Read CSV and get shape
        df = pd.read_csv(file_path)
        
        return {
            "success": True,
            "file_info": {
                "filename": path.name,
                "path": str(path.absolute()),
                "size_bytes": path.stat().st_size,
                "size_mb": round(path.stat().st_size / 1024 / 1024, 2)
            },
            "data_shape": {
                "rows": len(df),
                "columns": len(df.columns)
            },
            "column_names": df.columns.tolist()
        }
        
    except (FileNotFoundError, UnsupportedFormatError) as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error reading CSV: {str(e)}"}