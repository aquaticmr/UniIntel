"""CSV format specialized extractor"""

import csv
from typing import Any, Dict, List, Optional
from ..utils.logger import Logger


class CSVExtractor:
    """Specialized extractor for CSV files with advanced features"""
    
    def __init__(self):
        """Initialize CSV extractor"""
        self.logger = Logger(__name__)
    
    def extract_with_types(
        self,
        file_path: str,
        type_hints: Optional[Dict[str, str]] = None,
        delimiter: str = ',',
        encoding: str = 'utf-8'
    ) -> Dict[str, Any]:
        """
        Extract CSV with type inference
        
        Args:
            file_path: Path to CSV file
            type_hints: Optional type hints for columns
            delimiter: CSV delimiter
            encoding: File encoding
            
        Returns:
            Extracted data with type information
        """
        rows = []
        headers = None
        
        with open(file_path, 'r', encoding=encoding) as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            headers = reader.fieldnames
            
            for row in reader:
                rows.append(row)
        
        # Type conversion if hints provided
        if type_hints:
            rows = self._convert_types(rows, type_hints)
        
        return {
            "format": "csv",
            "headers": headers,
            "rows": rows,
            "row_count": len(rows),
            "column_count": len(headers) if headers else 0
        }
    
    def extract_filtered(
        self,
        file_path: str,
        filter_func,
        delimiter: str = ',',
        encoding: str = 'utf-8'
    ) -> Dict[str, Any]:
        """
        Extract CSV with filtering
        
        Args:
            file_path: Path to CSV file
            filter_func: Filter function to apply to rows
            delimiter: CSV delimiter
            encoding: File encoding
            
        Returns:
            Filtered extracted data
        """
        rows = []
        headers = None
        
        with open(file_path, 'r', encoding=encoding) as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            headers = reader.fieldnames
            
            for row in reader:
                if filter_func(row):
                    rows.append(row)
        
        return {
            "format": "csv",
            "headers": headers,
            "rows": rows,
            "row_count": len(rows),
            "column_count": len(headers) if headers else 0
        }
    
    def _convert_types(self, rows: List[Dict], type_hints: Dict[str, str]) -> List[Dict]:
        """Convert column types based on hints"""
        converted_rows = []
        
        for row in rows:
            converted_row = {}
            for col, value in row.items():
                if col in type_hints:
                    try:
                        hint = type_hints[col].lower()
                        if hint == 'int':
                            converted_row[col] = int(value)
                        elif hint == 'float':
                            converted_row[col] = float(value)
                        elif hint == 'bool':
                            converted_row[col] = value.lower() in ('true', '1', 'yes')
                        else:
                            converted_row[col] = value
                    except ValueError:
                        self.logger.warning(f"Type conversion failed for {col}={value}")
                        converted_row[col] = value
                else:
                    converted_row[col] = value
            converted_rows.append(converted_row)
        
        return converted_rows
