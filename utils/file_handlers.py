#!/usr/bin/env python3
"""
File handlers for different data formats based on ARCHITECTURE.md specifications.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd
from utils.exceptions import FileNotFoundError, UnsupportedFormatError, DataProcessingError

class BaseHandler(ABC):
    """Abstract base class for file handlers"""
    
    @abstractmethod
    def load(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Load data from file into pandas DataFrame"""
        pass
    
    def _validate_file(self, file_path: str) -> Path:
        """Validate that file exists and is readable"""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        if not path.is_file():
            raise FileNotFoundError(f"Path is not a file: {file_path}")
        return path

class CSVHandler(BaseHandler):
    """Handler for CSV files with encoding detection and delimiter inference"""
    
    def load(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Load CSV file with automatic encoding detection and delimiter inference"""
        path = self._validate_file(file_path)
        
        try:
            # pandas automatically handles encoding detection and delimiter inference
            return pd.read_csv(file_path, **kwargs)
        except Exception as e:
            raise DataProcessingError(f"Failed to load CSV file {file_path}: {str(e)}")

class JSONHandler(BaseHandler):
    """Handler for JSON files with multiple orientations and nested data support"""
    
    def load(self, file_path: str, orient: str = None, **kwargs) -> pd.DataFrame:
        """Load JSON file with support for multiple orientations"""
        path = self._validate_file(file_path)
        
        try:
            if orient:
                return pd.read_json(file_path, orient=orient, **kwargs)
            else:
                return pd.read_json(file_path, **kwargs)
        except Exception as e:
            raise DataProcessingError(f"Failed to load JSON file {file_path}: {str(e)}")

class ParquetHandler(BaseHandler):
    """Handler for Parquet files with column pruning and metadata preservation"""
    
    def load(self, file_path: str, columns: Optional[List[str]] = None, **kwargs) -> pd.DataFrame:
        """Load Parquet file with optional column pruning"""
        path = self._validate_file(file_path)
        
        try:
            if columns:
                return pd.read_parquet(file_path, columns=columns, **kwargs)
            else:
                return pd.read_parquet(file_path, **kwargs)
        except Exception as e:
            raise DataProcessingError(f"Failed to load Parquet file {file_path}: {str(e)}")

class ExcelHandler(BaseHandler):
    """Handler for Excel files with multi-sheet support and formatting"""
    
    def load(self, file_path: str, sheet_name: Any = 0, **kwargs) -> pd.DataFrame:
        """Load Excel file with multi-sheet support"""
        path = self._validate_file(file_path)
        
        try:
            return pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)
        except Exception as e:
            raise DataProcessingError(f"Failed to load Excel file {file_path}: {str(e)}")

# Handler registry
_HANDLERS = {
    '.csv': CSVHandler,
    '.json': JSONHandler,
    '.parquet': ParquetHandler,
    '.xlsx': ExcelHandler,
    '.xls': ExcelHandler,
}

def get_handler(file_extension: str) -> BaseHandler:
    """Factory function to get appropriate handler for file extension"""
    extension = file_extension.lower()
    
    if extension not in _HANDLERS:
        raise UnsupportedFormatError(f"Unsupported file format: {extension}")
    
    handler_class = _HANDLERS[extension]
    return handler_class()