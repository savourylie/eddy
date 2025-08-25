#!/usr/bin/env python3
"""
Eddy MCP HTTP Server - Minimal conversion from stdio to HTTP
"""

from fastapi import FastAPI, UploadFile, File
from fastmcp import FastMCP
import tempfile
import os
from pathlib import Path

# Import your existing modular tools (unchanged!)
from tools.data_loading import load_file as load_file_tool
from tools.quality_analysis import analyze_data_quality as analyze_data_quality_tool
from tools.statistics import compute_statistics as compute_statistics_tool
# ... etc

# Create both FastAPI and FastMCP instances
app = FastAPI(title="Eddy EDA Server", version="1.0.0")
mcp = FastMCP("Eddy EDA Server")

# File upload endpoint
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload a file and return temporary path for MCP tools"""
    # Save to temp location
    temp_dir = Path(tempfile.mkdtemp())
    temp_path = temp_dir / file.filename
    
    with open(temp_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    return {
        "success": True,
        "temp_path": str(temp_path),
        "filename": file.filename,
        "size": len(content)
    }

# Your existing MCP tools (unchanged!)
@mcp.tool()
def load_file(file_path: str, preview_rows: int = 10):
    """Load and preview data files"""
    return load_file_tool(file_path, preview_rows)

@mcp.tool()
def analyze_data_quality(file_path: str):
    """Analyze data quality"""
    return analyze_data_quality_tool(file_path)

# ... rest of your tools unchanged

# Combined server - serve both HTTP and MCP
if __name__ == "__main__":
    import uvicorn
    from fastmcp.server.sse import create_sse_transport
    
    # Mount MCP on HTTP with SSE transport
    mcp_transport = create_sse_transport(mcp)
    app.mount("/mcp", mcp_transport)
    
    # Run server
    uvicorn.run(app, host="0.0.0.0", port=8000)