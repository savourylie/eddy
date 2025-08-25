#!/usr/bin/env python3
"""
Eddy MCP Server - Instant EDA for CSV, Parquet, JSON and Excel files.
Modular architecture implementation following ARCHITECTURE.md specifications.
"""

import json
from typing import Any, Dict, Optional, List
from fastmcp import FastMCP

# Import our modular components
from tools.data_loading import load_file as load_file_tool
from tools.quality_analysis import analyze_data_quality as analyze_data_quality_tool
from tools.statistics import compute_statistics as compute_statistics_tool
from tools.type_inference import infer_data_types as infer_data_types_tool
from tools.visualization import create_visualization as create_visualization_tool
from tools.column_analysis import get_column_summary as get_column_summary_tool
from tools.csv_info import get_csv_info as get_csv_info_tool
from utils.file_handlers import get_handler

# Initialize the MCP server
mcp = FastMCP("Eddy EDA Server")

# MCP Tools - Connect our modular functions to the MCP framework
@mcp.tool()
def load_file(
    file_path: str,
    preview_rows: int = 10
) -> Dict[str, Any]:
    """
    Load and preview data files with automatic format detection.
    
    Supports CSV, JSON, Parquet, and Excel files with comprehensive metadata.
    
    Args:
        file_path: Path to the data file
        preview_rows: Number of rows to show in preview (default: 10)
        
    Returns:
        Dictionary with file info, preview data, and schema
    """
    try:
        return load_file_tool(file_path, preview_rows)
    except Exception as e:
        return {"success": False, "error": f"Load file error: {str(e)}"}

@mcp.tool()
def analyze_data_quality(file_path: str) -> Dict[str, Any]:
    """
    Analyze data quality including missing values, duplicates, and basic statistics.
    
    Args:
        file_path: Path to the data file
        
    Returns:
        Dictionary with comprehensive data quality assessment
    """
    try:
        return analyze_data_quality_tool(file_path)
    except Exception as e:
        return {"success": False, "error": f"Data quality analysis error: {str(e)}"}

@mcp.tool()
def compute_statistics(
    file_path: str,
    columns: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Compute comprehensive statistical analysis of the dataset.
    
    Args:
        file_path: Path to the data file
        columns: Specific columns to analyze (optional)
        
    Returns:
        Dictionary with descriptive statistics and correlations
    """
    try:
        return compute_statistics_tool(file_path, columns)
    except Exception as e:
        return {"success": False, "error": f"Statistics computation error: {str(e)}"}

@mcp.tool()
def infer_data_types(file_path: str) -> Dict[str, Any]:
    """
    Analyze current data types and suggest optimizations.
    
    Args:
        file_path: Path to the data file
        
    Returns:
        Dictionary with current types, suggested optimizations, and memory savings
    """
    try:
        return infer_data_types_tool(file_path)
    except Exception as e:
        return {"success": False, "error": f"Type inference error: {str(e)}"}

@mcp.tool()
def create_visualization(
    file_path: str,
    chart_type: str,
    x_column: Optional[str] = None,
    y_column: Optional[str] = None,
    color_column: Optional[str] = None,
    title: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create data visualizations with support for multiple chart types.
    
    Supported chart types: scatter, histogram, bar, line, box, correlation_heatmap
    
    Args:
        file_path: Path to the data file
        chart_type: Type of chart to create
        x_column: Column for x-axis (required for most charts)
        y_column: Column for y-axis (required for scatter, line)
        color_column: Column for color coding (optional)
        title: Custom title for the chart
        
    Returns:
        Dictionary with base64-encoded chart image and metadata
    """
    try:
        return create_visualization_tool(file_path, chart_type, x_column, y_column, color_column, title)
    except Exception as e:
        return {"success": False, "error": f"Visualization error: {str(e)}"}

@mcp.tool()
def get_column_summary(
    file_path: str,
    column_name: str
) -> Dict[str, Any]:
    """
    Get detailed analysis of a specific column.
    
    Args:
        file_path: Path to the data file
        column_name: Name of the column to analyze
        
    Returns:
        Dictionary with comprehensive column analysis
    """
    try:
        return get_column_summary_tool(file_path, column_name)
    except Exception as e:
        return {"success": False, "error": f"Column analysis error: {str(e)}"}

@mcp.tool()
def get_csv_info(file_path: str) -> Dict[str, Any]:
    """
    Get basic information about a CSV file (rows and columns count).
    
    Args:
        file_path: Path to the CSV file
        
    Returns:
        Dictionary with file info and data shape
    """
    try:
        return get_csv_info_tool(file_path)
    except Exception as e:
        return {"success": False, "error": f"CSV info error: {str(e)}"}

# MCP Resources
@mcp.resource("schema://{file_path}")
def get_schema(file_path: str) -> str:
    """Get the schema of a data file"""
    try:
        handler = get_handler(file_path)
        df = handler.load(file_path)
        schema_info = {
            "columns": list(df.columns),
            "dtypes": df.dtypes.astype(str).to_dict(),
            "shape": df.shape,
            "memory_usage": df.memory_usage(deep=True).to_dict()
        }
        return json.dumps(schema_info, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Schema extraction failed: {str(e)}"})

@mcp.resource("preview://{file_path}")
def get_preview(file_path: str) -> str:
    """Get a preview of a data file"""
    try:
        handler = get_handler(file_path)
        df = handler.load(file_path)
        preview = {
            "head": df.head().to_dict(orient="records"),
            "columns": list(df.columns),
            "shape": df.shape
        }
        return json.dumps(preview, indent=2, default=str)
    except Exception as e:
        return json.dumps({"error": f"Preview generation failed: {str(e)}"})

# MCP Prompts
@mcp.prompt()
def analyze_dataset_prompt(file_path: str) -> str:
    """Generate a comprehensive analysis prompt for a dataset"""
    return f"""
Please analyze the dataset at {file_path}. I'd like you to:

1. **Load and Preview**: Load the file and show me the basic structure
2. **Data Quality**: Analyze data quality issues (missing values, duplicates, etc.)
3. **Statistical Summary**: Compute descriptive statistics and correlations
4. **Type Analysis**: Review data types and suggest optimizations
5. **Visualizations**: Create relevant charts to understand the data
6. **Column Deep-Dive**: Pick 2-3 interesting columns for detailed analysis

Use the available Eddy MCP tools to perform this analysis systematically.
"""

if __name__ == "__main__":
    mcp.run()