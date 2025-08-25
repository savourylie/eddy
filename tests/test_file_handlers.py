#!/usr/bin/env python3
"""
Tests for file handler modules based on ARCHITECTURE.md specifications.
"""

import pytest
import tempfile
import pandas as pd
from pathlib import Path
import json

# Test data setup
@pytest.fixture
def test_data():
    """Sample test data as DataFrame"""
    return pd.DataFrame({
        'id': [1, 2, 3, 4, 5],
        'name': ['Alice', 'Bob', 'Charlie', None, 'Eve'],
        'age': [25, 30, 35, 40, 45],
        'salary': [50000.0, 60000.0, 70000.0, 80000.0, 90000.0],
        'department': ['Engineering', 'Sales', 'Engineering', 'HR', 'Sales']
    })

@pytest.fixture
def test_files(test_data):
    """Create test files in various formats"""
    temp_dir = Path(tempfile.mkdtemp())
    
    files = {}
    
    # CSV file
    csv_path = temp_dir / "test.csv"
    test_data.to_csv(csv_path, index=False)
    files['csv'] = str(csv_path)
    
    # JSON file
    json_path = temp_dir / "test.json"
    test_data.to_json(json_path, orient='records')
    files['json'] = str(json_path)
    
    # Parquet file
    parquet_path = temp_dir / "test.parquet"
    test_data.to_parquet(parquet_path, index=False)
    files['parquet'] = str(parquet_path)
    
    # Excel file
    excel_path = temp_dir / "test.xlsx"
    test_data.to_excel(excel_path, index=False)
    files['excel'] = str(excel_path)
    
    return files

class TestCSVHandler:
    """Test CSV file handler according to architecture specs"""
    
    def test_csv_handler_exists(self):
        """Test that CSVHandler class exists"""
        from utils.file_handlers import CSVHandler
        assert CSVHandler is not None
    
    def test_csv_handler_loads_data(self, test_files):
        """Test CSV handler loads data correctly"""
        from utils.file_handlers import CSVHandler
        handler = CSVHandler()
        df = handler.load(test_files['csv'])
        assert len(df) == 5
        assert 'name' in df.columns
    
    def test_csv_handler_encoding_detection(self, test_files):
        """Test CSV handler detects encoding"""
        from utils.file_handlers import CSVHandler
        handler = CSVHandler()
        # Should handle encoding automatically
        df = handler.load(test_files['csv'])
        assert df is not None
    
    def test_csv_handler_delimiter_inference(self, test_files):
        """Test CSV handler infers delimiter"""
        from utils.file_handlers import CSVHandler
        handler = CSVHandler()
        # Should handle delimiter automatically
        df = handler.load(test_files['csv'])
        assert len(df.columns) == 5

class TestJSONHandler:
    """Test JSON file handler according to architecture specs"""
    
    def test_json_handler_exists(self):
        """Test that JSONHandler class exists"""
        from utils.file_handlers import JSONHandler
        assert JSONHandler is not None
    
    def test_json_handler_loads_data(self, test_files):
        """Test JSON handler loads data correctly"""
        from utils.file_handlers import JSONHandler
        handler = JSONHandler()
        df = handler.load(test_files['json'])
        assert len(df) == 5
        assert 'name' in df.columns
    
    def test_json_handler_multiple_orientations(self, test_files):
        """Test JSON handler supports multiple orientations"""
        from utils.file_handlers import JSONHandler
        handler = JSONHandler()
        df = handler.load(test_files['json'], orient='records')
        assert df is not None

class TestParquetHandler:
    """Test Parquet file handler according to architecture specs"""
    
    def test_parquet_handler_exists(self):
        """Test that ParquetHandler class exists"""
        from utils.file_handlers import ParquetHandler
        assert ParquetHandler is not None
    
    def test_parquet_handler_loads_data(self, test_files):
        """Test Parquet handler loads data correctly"""
        from utils.file_handlers import ParquetHandler
        handler = ParquetHandler()
        df = handler.load(test_files['parquet'])
        assert len(df) == 5
        assert 'name' in df.columns
    
    def test_parquet_handler_column_pruning(self, test_files):
        """Test Parquet handler supports column pruning"""
        from utils.file_handlers import ParquetHandler
        handler = ParquetHandler()
        df = handler.load(test_files['parquet'], columns=['name', 'age'])
        assert list(df.columns) == ['name', 'age']

class TestExcelHandler:
    """Test Excel file handler according to architecture specs"""
    
    def test_excel_handler_exists(self):
        """Test that ExcelHandler class exists"""
        from utils.file_handlers import ExcelHandler
        assert ExcelHandler is not None
    
    def test_excel_handler_loads_data(self, test_files):
        """Test Excel handler loads data correctly"""
        from utils.file_handlers import ExcelHandler
        handler = ExcelHandler()
        df = handler.load(test_files['excel'])
        assert len(df) == 5
        assert 'name' in df.columns
    
    def test_excel_handler_multi_sheet_support(self, test_files):
        """Test Excel handler supports multi-sheet files"""
        from utils.file_handlers import ExcelHandler
        handler = ExcelHandler()
        # Should be able to specify sheet_name
        df = handler.load(test_files['excel'], sheet_name=0)
        assert df is not None

class TestFileHandlerFactory:
    """Test file handler factory pattern"""
    
    def test_handler_factory_exists(self):
        """Test that handler factory exists"""
        from utils.file_handlers import get_handler
        assert get_handler is not None
    
    def test_handler_factory_returns_correct_handler(self):
        """Test factory returns correct handler for each format"""
        from utils.file_handlers import get_handler, CSVHandler, JSONHandler, ParquetHandler, ExcelHandler
        
        assert isinstance(get_handler('.csv'), CSVHandler)
        assert isinstance(get_handler('.json'), JSONHandler)  
        assert isinstance(get_handler('.parquet'), ParquetHandler)
        assert isinstance(get_handler('.xlsx'), ExcelHandler)
    
    def test_handler_factory_raises_for_unsupported(self):
        """Test factory raises error for unsupported formats"""
        from utils.file_handlers import get_handler
        from utils.exceptions import UnsupportedFormatError
        
        with pytest.raises(UnsupportedFormatError):
            get_handler('.txt')