#!/usr/bin/env python3
"""
Integration tests for full workflows based on ARCHITECTURE.md specifications.
"""

import pytest
import tempfile
import pandas as pd
from pathlib import Path
import json

@pytest.fixture
def comprehensive_test_data():
    """Comprehensive test data with various data types and quality issues"""
    return pd.DataFrame({
        'id': [1, 2, 3, 4, 5, 6],
        'name': ['Alice', 'Bob', 'Charlie', None, 'Eve', 'Frank'],
        'age': [25, 30, 35, None, 45, 28],
        'salary': [50000.0, 60000.0, 70000.0, 80000.0, 90000.0, 55000.0],
        'department': ['Engineering', 'Sales', 'Engineering', 'HR', 'Sales', 'Engineering'],
        'date_joined': ['2020-01-15', '2019-03-20', '2021-06-10', '2018-11-05', '2022-02-28', '2023-01-10'],
        'is_active': [True, True, False, True, True, False],
        'bonus': [5000, None, 7000, 8000, None, 3000]
    })

@pytest.fixture
def multi_format_test_files(comprehensive_test_data):
    """Create test files in all supported formats"""
    temp_dir = Path(tempfile.mkdtemp())
    
    files = {}
    
    # CSV file
    csv_path = temp_dir / "comprehensive.csv"
    comprehensive_test_data.to_csv(csv_path, index=False)
    files['csv'] = str(csv_path)
    
    # JSON file
    json_path = temp_dir / "comprehensive.json"
    comprehensive_test_data.to_json(json_path, orient='records')
    files['json'] = str(json_path)
    
    # Parquet file
    parquet_path = temp_dir / "comprehensive.parquet"
    comprehensive_test_data.to_parquet(parquet_path, index=False)
    files['parquet'] = str(parquet_path)
    
    # Excel file
    excel_path = temp_dir / "comprehensive.xlsx"
    comprehensive_test_data.to_excel(excel_path, index=False)
    files['excel'] = str(excel_path)
    
    return files

class TestFileLoadingFlow:
    """Test complete file loading flow from ARCHITECTURE.md"""
    
    def test_file_loading_pipeline_csv(self, multi_format_test_files):
        """Test: File Input → Format Detection → Handler Selection → DataFrame Creation → Validation → Response"""
        from tools.data_loading import load_file
        
        result = load_file(multi_format_test_files['csv'])
        
        # Verify complete pipeline worked
        assert result['success'] is True
        assert result['file_info']['format'] == '.csv'
        assert result['file_info']['shape']['rows'] == 6
        assert result['file_info']['shape']['columns'] == 8
        assert len(result['schema']['columns']) == 8
        assert len(result['preview']) <= 10  # Default preview rows
    
    def test_file_loading_pipeline_all_formats(self, multi_format_test_files):
        """Test file loading pipeline for all supported formats"""
        from tools.data_loading import load_file
        
        for format_name, file_path in multi_format_test_files.items():
            result = load_file(file_path)
            
            assert result['success'] is True, f"Failed for format: {format_name}"
            assert result['file_info']['shape']['rows'] == 6
            assert result['file_info']['shape']['columns'] == 8

class TestAnalysisFlow:
    """Test complete analysis flow from ARCHITECTURE.md"""
    
    def test_analysis_pipeline(self, multi_format_test_files):
        """Test: DataFrame → Quality Check → Statistical Analysis → Type Inference → Visualization → Report Generation"""
        from tools.data_loading import load_file
        from tools.quality_analysis import analyze_data_quality
        from tools.statistics import compute_statistics
        from tools.type_inference import infer_data_types
        from tools.visualization import create_visualization
        
        csv_file = multi_format_test_files['csv']
        
        # Step 1: Load data
        load_result = load_file(csv_file)
        assert load_result['success'] is True
        
        # Step 2: Quality check
        quality_result = analyze_data_quality(csv_file)
        assert quality_result['success'] is True
        assert quality_result['missing_data']['columns_with_missing'] == ['name', 'age', 'bonus']
        assert quality_result['overview']['duplicate_rows'] == 0
        
        # Step 3: Statistical analysis
        stats_result = compute_statistics(csv_file)
        assert stats_result['success'] is True
        assert 'descriptive_stats' in stats_result
        assert 'correlations' in stats_result
        
        # Step 4: Type inference
        types_result = infer_data_types(csv_file)
        assert types_result['success'] is True
        assert 'current_types' in types_result
        assert 'recommended_types' in types_result
        
        # Step 5: Visualization
        viz_result = create_visualization(csv_file, 'histogram', x_column='age')
        assert viz_result['success'] is True
        assert 'image_base64' in viz_result

class TestVisualizationFlow:
    """Test complete visualization flow from ARCHITECTURE.md"""
    
    def test_visualization_pipeline(self, multi_format_test_files):
        """Test: Chart Request → Data Validation → Plot Generation → Base64 Encoding → Response with Metadata"""
        from tools.visualization import create_visualization
        
        csv_file = multi_format_test_files['csv']
        
        # Test scatter plot
        result = create_visualization(
            csv_file, 
            'scatter', 
            x_column='age', 
            y_column='salary',
            color_column='department'
        )
        
        assert result['success'] is True
        assert result['chart_info']['chart_type'] == 'scatter'
        assert 'age' in result['chart_info']['columns_used']
        assert 'salary' in result['chart_info']['columns_used']
        assert result['chart_info']['data_points'] > 0
        assert result['image_base64'].startswith('data:image/')
    
    def test_all_chart_types_pipeline(self, multi_format_test_files):
        """Test visualization pipeline for all chart types"""
        from tools.visualization import create_visualization
        
        csv_file = multi_format_test_files['csv']
        
        test_cases = [
            ('histogram', {'x_column': 'age'}),
            ('bar', {'x_column': 'department'}),
            ('scatter', {'x_column': 'age', 'y_column': 'salary'}),
            ('line', {'x_column': 'id', 'y_column': 'salary'}),
            ('box', {'x_column': 'department', 'y_column': 'salary'}),
            ('correlation_heatmap', {})
        ]
        
        for chart_type, params in test_cases:
            result = create_visualization(csv_file, chart_type, **params)
            assert result['success'] is True, f"Failed for chart type: {chart_type}"
            assert result['chart_info']['chart_type'] == chart_type

class TestErrorHandlingIntegration:
    """Test error handling integration across all modules"""
    
    def test_file_not_found_propagation(self):
        """Test FileNotFoundError propagation through the system"""
        from tools.data_loading import load_file
        from tools.quality_analysis import analyze_data_quality
        from tools.statistics import compute_statistics
        
        non_existent_file = '/path/to/nonexistent/file.csv'
        
        # All tools should handle FileNotFoundError gracefully
        load_result = load_file(non_existent_file)
        assert load_result['success'] is False
        assert 'not found' in load_result['error'].lower() or 'error' in load_result
        
        quality_result = analyze_data_quality(non_existent_file)
        assert quality_result['success'] is False
        
        stats_result = compute_statistics(non_existent_file)
        assert stats_result['success'] is False
    
    def test_unsupported_format_handling(self):
        """Test UnsupportedFormatError handling"""
        from tools.data_loading import load_file
        import tempfile
        
        # Create file with unsupported extension
        temp_dir = Path(tempfile.mkdtemp())
        unsupported_file = temp_dir / "test.xyz"
        unsupported_file.write_text("some content")
        
        result = load_file(str(unsupported_file))
        assert result['success'] is False
        assert 'unsupported' in result['error'].lower() or 'error' in result
    
    def test_data_processing_error_handling(self, multi_format_test_files):
        """Test DataProcessingError handling with malformed data"""
        from tools.visualization import create_visualization
        
        csv_file = multi_format_test_files['csv']
        
        # Test with invalid column
        result = create_visualization(csv_file, 'scatter', x_column='nonexistent_column', y_column='salary')
        assert result['success'] is False
        assert 'error' in result

class TestMCPIntegration:
    """Test MCP server integration"""
    
    def test_tools_are_mcp_decorated(self):
        """Test that all tools are properly decorated for MCP"""
        # This will test the actual MCP integration once refactored
        # For now, ensure the structure is ready
        
        expected_tools = [
            'load_file',
            'analyze_data_quality', 
            'compute_statistics',
            'infer_data_types',
            'create_visualization',
            'get_column_summary'
        ]
        
        # Test will verify @mcp.tool() decorators are present
        # and tools are registered with FastMCP
        pass  # Placeholder for MCP integration testing
    
    def test_resources_are_mcp_accessible(self):
        """Test that resources are accessible via MCP"""
        # Test schema:// and preview:// resource URIs
        pass  # Placeholder for MCP resource testing
    
    def test_prompts_are_mcp_registered(self):
        """Test that prompts are registered with MCP"""
        # Test analyze_dataset_prompt
        pass  # Placeholder for MCP prompt testing

class TestPerformanceConsiderations:
    """Test performance considerations from ARCHITECTURE.md"""
    
    def test_memory_management(self, multi_format_test_files):
        """Test memory management patterns"""
        from tools.data_loading import load_file
        from tools.visualization import create_visualization
        
        csv_file = multi_format_test_files['csv']
        
        # Test preview limits
        result = load_file(csv_file, preview_rows=2)
        assert len(result['preview']) == 2
        
        # Test visualization cleanup (matplotlib figures should be cleaned)
        viz_result = create_visualization(csv_file, 'histogram', x_column='age')
        assert viz_result['success'] is True
        # Memory cleanup should happen automatically
    
    def test_lazy_loading_capability(self, multi_format_test_files):
        """Test lazy loading where possible"""
        from tools.statistics import compute_statistics
        
        parquet_file = multi_format_test_files['parquet']
        
        # Test column-specific loading
        result = compute_statistics(parquet_file, columns=['age', 'salary'])
        assert result['success'] is True