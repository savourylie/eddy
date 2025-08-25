#!/usr/bin/env python3
"""
Custom exception hierarchy for Eddy MCP Server based on ARCHITECTURE.md.
"""

class EddyError(Exception):
    """Base exception for all Eddy operations"""
    pass

class FileNotFoundError(EddyError):
    """Raised when a requested file cannot be found"""
    pass

class UnsupportedFormatError(EddyError):
    """Raised when an unsupported file format is encountered"""
    pass

class DataProcessingError(EddyError):
    """Raised when data processing operations fail"""
    pass

class VisualizationError(EddyError):
    """Raised when visualization generation fails"""
    pass