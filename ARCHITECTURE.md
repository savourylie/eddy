# Eddy MCP Server Architecture

## System Overview

Eddy is a Model Context Protocol (MCP) server that provides comprehensive Exploratory Data Analysis (EDA) capabilities. It acts as an intelligent data analysis bridge between AI assistants (like Claude) and structured data files.

```mermaid
graph TB
    subgraph "Client Layer"
        A[Claude Desktop] --> B[MCP Client]
        C[Custom MCP Client] --> B
    end
    
    subgraph "Eddy MCP Server"
        B --> D[FastMCP Framework]
        D --> E[Tools Layer]
        D --> F[Resources Layer] 
        D --> G[Prompts Layer]
    end
    
    subgraph "Tools Layer"
        E --> H[Data Loading]
        E --> I[Quality Analysis]
        E --> J[Statistics]
        E --> K[Type Inference]
        E --> L[Visualization]
        E --> M[Column Analysis]
    end
    
    subgraph "Data Processing"
        H --> N[File Handlers]
        I --> N
        J --> N
        K --> N
        L --> N
        M --> N
        
        N --> O[CSV Handler]
        N --> P[JSON Handler]
        N --> Q[Parquet Handler]
        N --> R[Excel Handler]
    end
    
    subgraph "Output Generation"
        L --> S[Matplotlib Charts]
        L --> T[Base64 Encoding]
        J --> U[Statistical Reports]
        I --> V[Quality Reports]
    end
```

## Core Components

### 1. **MCP Interface Layer**
- **Framework**: FastMCP for simplified MCP server development
- **Transport**: Standard JSON-RPC over stdio
- **Error Handling**: Custom EddyError exceptions with user-friendly messages

### 2. **Tools (AI-Callable Functions)**

| Tool | Purpose | Inputs | Outputs |
|------|---------|--------|---------|
| `load_file` | Load and preview data | file_path, preview_rows | File info, schema, preview |
| `analyze_data_quality` | Assess data quality | file_path | Missing data, duplicates, completeness |
| `compute_statistics` | Generate statistics | file_path, columns | Descriptive stats, correlations |
| `infer_data_types` | Suggest optimal types | file_path | Type recommendations |
| `create_visualization` | Generate charts | file_path, chart_type, columns | Base64 image, chart info |
| `get_column_summary` | Analyze specific column | file_path, column_name | Detailed column metrics |

### 3. **Resources (AI-Accessible Data)**

| Resource URI | Description | Access Pattern |
|-------------|-------------|----------------|
| `schema://{file_path}` | Schema information | Direct file access |
| `preview://{file_path}` | Data preview | Direct file access |

### 4. **Prompts (Analysis Templates)**

| Prompt | Purpose | Parameters |
|--------|---------|------------|
| `analyze_dataset_prompt` | Comprehensive analysis template | file_path, analysis_focus |

## Data Processing Pipeline

### File Loading Flow
```
File Input → Format Detection → Handler Selection → DataFrame Creation → Validation → Response
```

### Analysis Flow
```
DataFrame → Quality Check → Statistical Analysis → Type Inference → Visualization → Report Generation
```

### Visualization Flow
```
Chart Request → Data Validation → Plot Generation → Base64 Encoding → Response with Metadata
```

## Supported File Formats

| Format | Extensions | Handler | Special Features |
|--------|------------|---------|------------------|
| CSV | `.csv` | pandas.read_csv | Encoding detection, delimiter inference |
| JSON | `.json` | pandas.read_json | Multiple orientations, nested data |
| Parquet | `.parquet` | pandas.read_parquet | Column pruning, metadata preservation |
| Excel | `.xlsx`, `.xls` | pandas.read_excel | Multi-sheet support, formatting |

## Chart Types & Capabilities

### Visualization Matrix

| Chart Type | Required Columns | Optional | Use Case |
|------------|-----------------|----------|----------|
| `scatter` | x_column, y_column | color_column | Relationships |
| `histogram` | x_column | bins | Distributions |
| `bar` | x_column | y_column | Categories/Counts |
| `line` | x_column, y_column | - | Trends |
| `box` | x_column | y_column | Distributions by group |
| `correlation_heatmap` | - | - | Feature relationships |

## Error Handling Strategy

### Custom Exception Hierarchy
```python
Exception
└── EddyError
    ├── FileNotFoundError
    ├── UnsupportedFormatError
    ├── DataProcessingError
    └── VisualizationError
```

### Response Format
```json
{
  "success": boolean,
  "error": "string (if success=false)",
  "data": object (if success=true)
}
```

## Performance Considerations

### Memory Management
- **Lazy Loading**: Only load required columns when possible
- **Preview Limits**: Default 10 rows, max 100 for previews
- **Plot Cleanup**: Explicit matplotlib figure cleanup after visualization

### File Size Limits
- **Default**: 500MB max file size (configurable via .env)
- **Streaming**: Future enhancement for large files
- **Sampling**: Automatic sampling for visualizations of large datasets

## Security Features

### File Access
- **Path Validation**: Ensures files exist and are readable
- **Format Verification**: Validates file extensions match content
- **Sandboxing**: No file write operations, read-only access

### Data Privacy
- **Local Processing**: All analysis happens locally, no external API calls
- **Memory Cleanup**: Dataframes cleared after operations
- **No Persistence**: No data caching or storage

## Extension Points

### Adding New File Formats
1. Extend `load_dataframe()` function
2. Add format detection logic
3. Implement pandas reader integration
4. Update documentation

### Adding New Chart Types
1. Extend `create_visualization()` function
2. Add matplotlib/plotly implementation
3. Define required parameters
4. Add to documentation matrix

### Adding New Analysis Tools
1. Create new `@mcp.tool()` decorated function
2. Follow error handling patterns
3. Return standardized response format
4. Add comprehensive docstring

## Testing Architecture

### Test Categories
- **Unit Tests**: Individual function testing
- **Integration Tests**: Full workflow testing
- **Data Tests**: Various file format validation
- **Error Tests**: Exception handling validation

### Test Data Strategy
- **Synthetic Data**: Generated test datasets with known properties
- **Edge Cases**: Missing data, empty files, large files
- **Format Variety**: All supported file types with different characteristics

This architecture provides a solid foundation for both local development and future commercial expansion.