#!/usr/bin/env python3
"""
Data loading tool based on ARCHITECTURE.md specifications.
"""

from pathlib import Path
from typing import Any, Dict
from utils.exceptions import EddyError
from utils.file_handlers import get_handler

def load_file(file_path: str, preview_rows: int = 10) -> Dict[str, Any]:
    """
    Load and preview a data file (CSV, JSON, Parquet, Excel).
    
    Args:
        file_path: Path to the data file
        preview_rows: Number of rows to include in preview (default: 10)
    
    Returns:
        Dictionary containing file info, schema, and data preview
    """
    try:
        # Get appropriate handler and load data
        path = Path(file_path)
        handler = get_handler(path.suffix)
        df = handler.load(file_path)
        
        return {
            "success": True,
            "file_info": {
                "path": str(path.absolute()),
                "filename": path.name,
                "format": path.suffix.lower(),
                "size_mb": round(path.stat().st_size / 1024 / 1024, 2),
                "shape": {"rows": df.shape[0], "columns": df.shape[1]},
            },
            "schema": {
                "columns": df.columns.tolist(),
                "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
            },
            "preview": df.head(preview_rows).to_dict('records'),
            "summary": {
                "numeric_columns": df.select_dtypes(include=['number']).columns.tolist(),
                "text_columns": df.select_dtypes(include=['object']).columns.tolist(),
                "datetime_columns": df.select_dtypes(include=['datetime']).columns.tolist(),
            }
        }
    except EddyError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {str(e)}"}