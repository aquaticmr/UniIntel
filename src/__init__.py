"""
Uni Extractor - Universal Data Extractor
A CPU-efficient extractor for multiple data formats
"""

__version__ = "1.0.0"
__author__ = "Data Engineering Team"

from .core.extractor import DataExtractor
from .core.parser import DataParser

__all__ = ["DataExtractor", "DataParser"]
