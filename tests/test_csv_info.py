#!/usr/bin/env python3
"""
Test script for the new CSV info tool
"""

from tools.csv_info import get_csv_info
import json

def test_csv_info_tool():
    """Test the CSV info tool with various scenarios"""
    
    print("🧪 Testing CSV Info Tool\n")
    
    # Test 1: Valid CSV file
    print("Test 1: Valid CSV file")
    result = get_csv_info('sample_data.csv')
    if result['success']:
        print(f"  ✅ Rows: {result['data_shape']['rows']}")
        print(f"  ✅ Columns: {result['data_shape']['columns']}")
        print(f"  ✅ File size: {result['file_info']['size_mb']} MB")
    else:
        print(f"  ❌ Error: {result['error']}")
    
    # Test 2: Non-existent file
    print("\nTest 2: Non-existent file")
    result = get_csv_info('missing.csv')
    if not result['success']:
        print(f"  ✅ Correctly caught error: {result['error']}")
    else:
        print("  ❌ Should have failed for missing file")
    
    # Test 3: Non-CSV file
    print("\nTest 3: Non-CSV file")
    result = get_csv_info('sample_data.json')
    if not result['success']:
        print(f"  ✅ Correctly rejected non-CSV: {result['error']}")
    else:
        print("  ❌ Should have failed for non-CSV file")
    
    print("\n🎉 CSV Info Tool testing complete!")

if __name__ == "__main__":
    test_csv_info_tool()