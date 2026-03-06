"""JSON format specialized extractor"""

import json
from typing import Any, Dict
from ..utils.logger import Logger


class JSONExtractor:
    """Specialized extractor for JSON files"""
    
    def __init__(self):
        """Initialize JSON extractor"""
        self.logger = Logger(__name__)
    
    def extract_with_jq(
        self,
        file_path: str,
        query: str = "."
    ) -> Dict[str, Any]:
        """
        Extract JSON with JQ-like query (simplified)
        
        Args:
            file_path: Path to JSON file
            query: JQ-like query string
            
        Returns:
            Extracted data
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Simple query implementation
        result = self._apply_query(data, query)
        
        return {
            "format": "json",
            "query": query,
            "result": result,
            "result_type": type(result).__name__
        }
    
    def extract_flatten(
        self,
        file_path: str,
        max_depth: int = 3
    ) -> Dict[str, Any]:
        """
        Extract and flatten JSON structure
        
        Args:
            file_path: Path to JSON file
            max_depth: Maximum depth for flattening
            
        Returns:
            Flattened data
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        flattened = self._flatten(data, max_depth=max_depth)
        
        return {
            "format": "json",
            "flattened": True,
            "data": flattened,
            "max_depth": max_depth
        }
    
    def _apply_query(self, data: Any, query: str) -> Any:
        """Apply simplified JQ-like query"""
        if query == ".":
            return data
        
        if query.startswith(".["):
            # Array index access
            idx_str = query[2:query.find("]")]
            try:
                idx = int(idx_str)
                if isinstance(data, list):
                    return data[idx]
            except (ValueError, IndexError):
                pass
        
        if query.startswith("."):
            # Object key access
            key = query[1:]
            if isinstance(data, dict):
                return data.get(key)
        
        return None
    
    def _flatten(self, data: Any, prefix: str = "", max_depth: int = 3, current_depth: int = 0) -> Dict:
        """Flatten nested JSON structure"""
        flattened = {}
        
        if current_depth >= max_depth:
            return {prefix: data} if prefix else {"value": data}
        
        if isinstance(data, dict):
            for key, value in data.items():
                new_key = f"{prefix}.{key}" if prefix else key
                if isinstance(value, (dict, list)):
                    flattened.update(self._flatten(value, new_key, max_depth, current_depth + 1))
                else:
                    flattened[new_key] = value
        elif isinstance(data, list):
            for i, item in enumerate(data):
                new_key = f"{prefix}[{i}]"
                if isinstance(item, (dict, list)):
                    flattened.update(self._flatten(item, new_key, max_depth, current_depth + 1))
                else:
                    flattened[new_key] = item
        else:
            flattened[prefix] = data
        
        return flattened
