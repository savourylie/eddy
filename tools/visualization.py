#!/usr/bin/env python3
"""
Visualization tool based on ARCHITECTURE.md specifications.
"""

from typing import Any, Dict, Optional
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
from utils.exceptions import EddyError, VisualizationError
from utils.file_handlers import get_handler

def create_visualization(
    file_path: str,
    chart_type: str = "scatter", 
    x_column: Optional[str] = None,
    y_column: Optional[str] = None,
    color_column: Optional[str] = None,
    title: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create data visualizations and return chart information.
    
    Args:
        file_path: Path to the data file
        chart_type: Type of chart (scatter, bar, histogram, line, box, correlation_heatmap)
        x_column: Column for x-axis (required for most charts)
        y_column: Column for y-axis (optional, required for scatter/line)
        color_column: Column to use for color coding (optional)
        title: Chart title (optional)
    
    Returns:
        Dictionary with chart information and base64 encoded plot
    """
    try:
        # Get appropriate handler and load data
        path = Path(file_path)
        handler = get_handler(path.suffix)
        df = handler.load(file_path)
        
        # Validate columns exist
        if x_column and x_column not in df.columns:
            return {"success": False, "error": f"Column '{x_column}' not found"}
        if y_column and y_column not in df.columns:
            return {"success": False, "error": f"Column '{y_column}' not found"}
        if color_column and color_column not in df.columns:
            return {"success": False, "error": f"Column '{color_column}' not found"}
        
        # Set up the plot
        plt.figure(figsize=(10, 6))
        
        columns_used = []
        data_points = len(df)
        
        if chart_type == "scatter":
            if not x_column or not y_column:
                return {"success": False, "error": "Scatter plot requires both x_column and y_column"}
            
            if color_column:
                # Handle categorical color column by converting to numeric codes
                if df[color_column].dtype == 'object':
                    color_data = df[color_column].astype('category').cat.codes
                else:
                    color_data = df[color_column]
                scatter = plt.scatter(df[x_column], df[y_column], c=color_data, alpha=0.6, cmap='viridis')
                plt.colorbar(scatter, label=color_column)
                columns_used = [x_column, y_column, color_column]
            else:
                plt.scatter(df[x_column], df[y_column], alpha=0.6)
                columns_used = [x_column, y_column]
            
            plt.xlabel(x_column)
            plt.ylabel(y_column)
            
        elif chart_type == "histogram":
            if not x_column:
                return {"success": False, "error": "Histogram requires x_column"}
            
            plt.hist(df[x_column].dropna(), bins=30, alpha=0.7, edgecolor='black')
            plt.xlabel(x_column)
            plt.ylabel('Frequency')
            columns_used = [x_column]
            
        elif chart_type == "bar":
            if not x_column:
                return {"success": False, "error": "Bar chart requires x_column"}
            
            if y_column:
                # Bar chart with y values
                df_grouped = df.groupby(x_column)[y_column].mean()
                df_grouped.plot(kind='bar')
                plt.ylabel(y_column)
                columns_used = [x_column, y_column]
            else:
                # Count plot
                df[x_column].value_counts().plot(kind='bar')
                plt.ylabel('Count')
                columns_used = [x_column]
            
            plt.xlabel(x_column)
            plt.xticks(rotation=45)
            
        elif chart_type == "line":
            if not x_column or not y_column:
                return {"success": False, "error": "Line chart requires both x_column and y_column"}
            
            plt.plot(df[x_column], df[y_column], marker='o')
            plt.xlabel(x_column)
            plt.ylabel(y_column)
            columns_used = [x_column, y_column]
            
        elif chart_type == "box":
            if not x_column:
                return {"success": False, "error": "Box plot requires x_column"}
            
            if y_column:
                # Box plot by groups
                df.boxplot(column=y_column, by=x_column)
                plt.suptitle('')  # Remove default title
                columns_used = [x_column, y_column]
            else:
                # Single box plot
                df[x_column].plot(kind='box')
                columns_used = [x_column]
            
        elif chart_type == "correlation_heatmap":
            # Get numeric columns for correlation
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) < 2:
                return {"success": False, "error": "Correlation heatmap requires at least 2 numeric columns"}
            
            corr_matrix = df[numeric_cols].corr()
            sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, 
                       square=True, fmt='.2f')
            columns_used = numeric_cols.tolist()
            
        else:
            return {"success": False, "error": f"Unsupported chart type: {chart_type}"}
        
        # Set title
        if title:
            plt.title(title)
        else:
            plt.title(f"{chart_type.title()} Chart")
        
        plt.tight_layout()
        
        # Convert to base64
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
        img_buffer.seek(0)
        
        image_base64 = base64.b64encode(img_buffer.getvalue()).decode()
        image_base64 = f"data:image/png;base64,{image_base64}"
        
        # Clean up
        plt.close()
        img_buffer.close()
        
        return {
            "success": True,
            "chart_info": {
                "chart_type": chart_type,
                "columns_used": columns_used,
                "data_points": data_points,
                "title": title or f"{chart_type.title()} Chart"
            },
            "image_base64": image_base64
        }
        
    except EddyError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        plt.close()  # Ensure cleanup on error
        return {"success": False, "error": f"Visualization error: {str(e)}"}