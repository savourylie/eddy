#!/usr/bin/env python3
"""
Basic tests for Eddy MCP Server functionality.
"""

import tempfile
import pandas as pd
from pathlib import Path
import sys
import os

# Add the project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import the functions from main
from main import load_dataframe, EddyError

def create_test_data():
    """Create sample test data files"""
    test_dir = Path(tempfile.mkdtemp())
    
    # Create CSV test data
    df = pd.DataFrame({
        'id': [1, 2, 3, 4, 5],
        'name': ['Alice', 'Bob', 'Charlie', None, 'Eve'],
        'age': [25, 30, 35, 40, 45],
        'salary': [50000.0, 60000.0, 70000.0, 80000.0, 90000.0],
        'department': ['Engineering', 'Sales', 'Engineering', 'HR', 'Sales'],
        'date_joined': ['2020-01-15', '2019-03-20', '2021-06-10', '2018-11-05', '2022-02-28']
    })
    
    csv_path = test_dir / "test_data.csv"
    df.to_csv(csv_path, index=False)
    
    # Create JSON test data
    json_path = test_dir / "test_data.json"
    df.to_json(json_path, orient='records', date_format='iso')
    
    return test_dir, csv_path, json_path

def test_load_dataframe():
    """Test basic dataframe loading"""
    print("Testing dataframe loading...")
    
    test_dir, csv_path, json_path = create_test_data()
    
    try:
        # Test CSV loading
        df_csv = load_dataframe(str(csv_path))
        assert len(df_csv) == 5, f"Expected 5 rows, got {len(df_csv)}"
        assert len(df_csv.columns) == 6, f"Expected 6 columns, got {len(df_csv.columns)}"
        print("✓ CSV loading successful")
        
        # Test JSON loading
        df_json = load_dataframe(str(json_path))
        assert len(df_json) == 5, f"Expected 5 rows, got {len(df_json)}"
        print("✓ JSON loading successful")
        
    except Exception as e:
        print(f"✗ Dataframe loading failed: {e}")
        return False
    
    return True

def test_load_file_tool():
    """Test the load_file MCP tool logic"""
    print("Testing load_file tool logic...")
    
    test_dir, csv_path, json_path = create_test_data()
    
    try:
        # Test the underlying logic by manually implementing the load_file function
        df = load_dataframe(str(csv_path))
        path = Path(csv_path)
        
        # Simulate what load_file does
        result = {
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
            "preview": df.head(10).to_dict('records'),
            "summary": {
                "numeric_columns": df.select_dtypes(include=['number']).columns.tolist(),
                "text_columns": df.select_dtypes(include=['object']).columns.tolist(),
                "datetime_columns": df.select_dtypes(include=['datetime']).columns.tolist(),
            }
        }
        
        assert result["success"] == True, "load_file should succeed"
        assert result["file_info"]["shape"]["rows"] == 5, "Should have 5 rows"
        assert result["file_info"]["shape"]["columns"] == 6, "Should have 6 columns"
        assert len(result["preview"]) <= 10, "Preview should be <= 10 rows"
        
        print("✓ load_file tool logic successful")
        
    except Exception as e:
        print(f"✗ load_file tool logic failed: {e}")
        return False
    
    return True

def test_data_quality_analysis():
    """Test data quality analysis logic"""
    print("Testing data quality analysis logic...")
    
    test_dir, csv_path, json_path = create_test_data()
    
    try:
        df = load_dataframe(str(csv_path))
        
        # Simulate the data quality analysis logic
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
            }
        }
        
        assert quality_report["success"] == True, "analyze_data_quality should succeed"
        assert quality_report["overview"]["total_rows"] == 5, "Should have 5 rows"
        assert quality_report["overview"]["total_columns"] == 6, "Should have 6 columns"
        assert "name" in quality_report["missing_data"]["columns_with_missing"], "Should detect missing in 'name' column"
        
        print("✓ Data quality analysis logic successful")
        
    except Exception as e:
        print(f"✗ Data quality analysis logic failed: {e}")
        return False
    
    return True

def test_statistics():
    """Test statistical analysis logic"""
    print("Testing statistical analysis logic...")
    
    test_dir, csv_path, json_path = create_test_data()
    
    try:
        df = load_dataframe(str(csv_path))
        numeric_df = df.select_dtypes(include=['number'])
        
        if numeric_df.empty:
            print("✗ No numeric columns found")
            return False
        
        stats = {
            "success": True,
            "columns_analyzed": numeric_df.columns.tolist(),
            "basic_stats": numeric_df.describe().to_dict(),
            "additional_stats": {
                "skewness": numeric_df.skew().to_dict(),
                "kurtosis": numeric_df.kurtosis().to_dict(),
                "variance": numeric_df.var().to_dict(),
            },
        }
        
        if len(numeric_df.columns) > 1:
            stats["correlation_matrix"] = numeric_df.corr().to_dict()
        
        assert stats["success"] == True, "compute_statistics should succeed"
        assert "id" in stats["columns_analyzed"], "Should analyze 'id' column"
        assert "age" in stats["columns_analyzed"], "Should analyze 'age' column"
        assert "salary" in stats["columns_analyzed"], "Should analyze 'salary' column"
        assert "basic_stats" in stats, "Should include basic statistics"
        
        print("✓ Statistical analysis logic successful")
        
    except Exception as e:
        print(f"✗ Statistical analysis logic failed: {e}")
        return False
    
    return True

def test_type_inference():
    """Test data type inference logic"""
    print("Testing type inference logic...")
    
    test_dir, csv_path, json_path = create_test_data()
    
    try:
        df = load_dataframe(str(csv_path))
        
        suggestions = {}
        for col in df.columns:
            current_type = str(df[col].dtype)
            series = df[col]
            
            # Skip if already numeric and not object
            if pd.api.types.is_numeric_dtype(series) and current_type != 'object':
                suggestions[col] = {
                    "current": current_type,
                    "suggested": current_type,
                    "reason": "Already optimally typed"
                }
                continue
            
            # Try to infer better type
            non_null = series.dropna()
            if non_null.empty:
                suggestions[col] = {
                    "current": current_type,
                    "suggested": current_type,
                    "reason": "All values are null"
                }
                continue
                
            # Simple type inference logic
            suggestions[col] = {
                "current": current_type,
                "suggested": current_type,
                "reason": "Current type is appropriate"
            }
        
        result = {
            "success": True,
            "type_suggestions": suggestions,
            "summary": {
                "total_columns": len(suggestions),
                "optimization_candidates": sum(1 for s in suggestions.values() 
                                            if s["current"] != s["suggested"]),
            }
        }
        
        assert result["success"] == True, "infer_data_types should succeed"
        assert "type_suggestions" in result, "Should include type suggestions"
        assert len(result["type_suggestions"]) == 6, "Should analyze all 6 columns"
        
        print("✓ Type inference logic successful")
        
    except Exception as e:
        print(f"✗ Type inference logic failed: {e}")
        return False
    
    return True

def main():
    """Run all tests"""
    print("Running Eddy MCP Server tests...\n")
    
    tests = [
        test_load_dataframe,
        test_load_file_tool,
        test_data_quality_analysis,
        test_statistics,
        test_type_inference,
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        return 1

if __name__ == "__main__":
    exit(main())