#!/usr/bin/env python3
"""
Tests for tools modules based on ARCHITECTURE.md specifications.
"""

import pytest
import tempfile
import pandas as pd
from pathlib import Path
from unittest.mock import Mock, patch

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
def test_file(test_data):
    """Create a test CSV file"""
    temp_dir = Path(tempfile.mkdtemp())
    csv_path = temp_dir / "test.csv"
    test_data.to_csv(csv_path, index=False)
    return str(csv_path)

class TestDataLoading:
    """Test data_loading.py tool according to architecture specs"""
    
    def test_load_file_tool_exists(self):
        """Test that load_file tool exists"""
        from tools.data_loading import load_file
        assert load_file is not None
    
    def test_load_file_returns_correct_structure(self, test_file):
        """Test load_file returns correct response structure"""
        from tools.data_loading import load_file
        
        result = load_file(test_file, preview_rows=3)
        
        assert result['success'] is True
        assert 'file_info' in result
        assert 'schema' in result
        assert 'preview' in result
        assert 'summary' in result
        
        # Test file_info structure
        file_info = result['file_info']
        assert 'path' in file_info
        assert 'filename' in file_info
        assert 'format' in file_info
        assert 'size_mb' in file_info
        assert 'shape' in file_info
        
        # Test schema structure
        schema = result['schema']
        assert 'columns' in schema
        assert 'dtypes' in schema
        
        # Test preview structure
        assert len(result['preview']) == 3
    
    def test_load_file_handles_preview_rows_parameter(self, test_file):
        """Test load_file respects preview_rows parameter"""
        from tools.data_loading import load_file
        
        result = load_file(test_file, preview_rows=2)
        assert len(result['preview']) == 2
    
    def test_load_file_handles_missing_file(self):
        """Test load_file handles missing file gracefully"""
        from tools.data_loading import load_file
        
        result = load_file('/nonexistent/file.csv')
        assert result['success'] is False
        assert 'error' in result

class TestQualityAnalysis:
    """Test quality_analysis.py tool according to architecture specs"""
    
    def test_analyze_data_quality_tool_exists(self):
        """Test that analyze_data_quality tool exists"""
        from tools.quality_analysis import analyze_data_quality
        assert analyze_data_quality is not None
    
    def test_analyze_data_quality_returns_correct_structure(self, test_file):
        """Test analyze_data_quality returns correct response structure"""
        from tools.quality_analysis import analyze_data_quality
        
        result = analyze_data_quality(test_file)
        
        assert result['success'] is True
        assert 'overview' in result
        assert 'missing_data' in result
        assert 'data_types' in result
        
        # Test overview structure
        overview = result['overview']
        assert 'total_rows' in overview
        assert 'total_columns' in overview
        assert 'memory_usage_mb' in overview
        assert 'duplicate_rows' in overview
        assert 'duplicate_percentage' in overview
        
        # Test missing_data structure
        missing_data = result['missing_data']
        assert 'columns_with_missing' in missing_data
        assert 'missing_counts' in missing_data
        assert 'missing_percentages' in missing_data
        assert 'complete_rows' in missing_data

class TestStatistics:
    """Test statistics.py tool according to architecture specs"""
    
    def test_compute_statistics_tool_exists(self):
        """Test that compute_statistics tool exists"""
        from tools.statistics import compute_statistics
        assert compute_statistics is not None
    
    def test_compute_statistics_returns_correct_structure(self, test_file):
        """Test compute_statistics returns correct response structure"""
        from tools.statistics import compute_statistics
        
        result = compute_statistics(test_file)
        
        assert result['success'] is True
        assert 'descriptive_stats' in result
        assert 'correlations' in result
        assert 'numeric_columns' in result
    
    def test_compute_statistics_handles_column_filter(self, test_file):
        """Test compute_statistics handles columns parameter"""
        from tools.statistics import compute_statistics
        
        result = compute_statistics(test_file, columns=['age', 'salary'])
        assert result['success'] is True
        # Should only analyze specified columns
        assert 'age' in str(result)
        assert 'salary' in str(result)

class TestTypeInference:
    """Test type_inference.py tool according to architecture specs"""
    
    def test_infer_data_types_tool_exists(self):
        """Test that infer_data_types tool exists"""
        from tools.type_inference import infer_data_types
        assert infer_data_types is not None
    
    def test_infer_data_types_returns_correct_structure(self, test_file):
        """Test infer_data_types returns correct response structure"""
        from tools.type_inference import infer_data_types
        
        result = infer_data_types(test_file)
        
        assert result['success'] is True
        assert 'current_types' in result
        assert 'recommended_types' in result
        assert 'optimizations' in result

class TestVisualization:
    """Test visualization.py tool according to architecture specs"""
    
    def test_create_visualization_tool_exists(self):
        """Test that create_visualization tool exists"""
        from tools.visualization import create_visualization
        assert create_visualization is not None
    
    def test_create_visualization_returns_correct_structure(self, test_file):
        """Test create_visualization returns correct response structure"""
        from tools.visualization import create_visualization
        
        result = create_visualization(test_file, 'histogram', x_column='age')
        
        assert result['success'] is True
        assert 'chart_info' in result
        assert 'image_base64' in result
        
        # Test chart_info structure
        chart_info = result['chart_info']
        assert 'chart_type' in chart_info
        assert 'columns_used' in chart_info
        assert 'data_points' in chart_info
    
    def test_create_visualization_supports_all_chart_types(self, test_file):
        """Test create_visualization supports all chart types from architecture"""
        from tools.visualization import create_visualization
        
        chart_types = ['scatter', 'histogram', 'bar', 'line', 'box', 'correlation_heatmap']
        
        for chart_type in chart_types:
            if chart_type in ['scatter', 'line']:
                result = create_visualization(test_file, chart_type, x_column='age', y_column='salary')
            elif chart_type == 'correlation_heatmap':
                result = create_visualization(test_file, chart_type)
            else:
                result = create_visualization(test_file, chart_type, x_column='age')
            
            assert result['success'] is True, f"Failed for chart type: {chart_type}"

class TestColumnAnalysis:
    """Test column_analysis.py tool according to architecture specs"""
    
    def test_get_column_summary_tool_exists(self):
        """Test that get_column_summary tool exists"""
        from tools.column_analysis import get_column_summary
        assert get_column_summary is not None
    
    def test_get_column_summary_returns_correct_structure(self, test_file):
        """Test get_column_summary returns correct response structure"""
        from tools.column_analysis import get_column_summary
        
        result = get_column_summary(test_file, 'age')
        
        assert result['success'] is True
        assert 'column_info' in result
        assert 'statistics' in result
        assert 'data_quality' in result
        
        # Test column_info structure
        column_info = result['column_info']
        assert 'name' in column_info
        assert 'dtype' in column_info
        assert 'non_null_count' in column_info
    
    def test_get_column_summary_handles_invalid_column(self, test_file):
        """Test get_column_summary handles invalid column name"""
        from tools.column_analysis import get_column_summary
        
        result = get_column_summary(test_file, 'nonexistent_column')
        assert result['success'] is False
        assert 'error' in result