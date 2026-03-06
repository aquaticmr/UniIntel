"""Unit tests for data extractors"""

import unittest
import os
import json
import csv
import xml.etree.ElementTree as ET
import tempfile
from src.extractors.csv_extractor import CSVExtractor
from src.extractors.json_extractor import JSONExtractor
from src.extractors.xml_extractor import XMLExtractor
from src.extractors.text_extractor import TextExtractor


class TestCSVExtractor(unittest.TestCase):
    """Test CSVExtractor class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.extractor = CSVExtractor()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_extract_with_types(self):
        """Test type conversion in CSV extraction"""
        csv_file = os.path.join(self.temp_dir, 'test.csv')
        with open(csv_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['name', 'age', 'active'])
            writer.writerow(['Alice', '30', 'true'])
            writer.writerow(['Bob', '25', 'false'])
        
        result = self.extractor.extract_with_types(
            csv_file,
            type_hints={'age': 'int', 'active': 'bool'}
        )
        
        self.assertEqual(result['format'], 'csv')
        self.assertEqual(result['row_count'], 2)


class TestJSONExtractor(unittest.TestCase):
    """Test JSONExtractor class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.extractor = JSONExtractor()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_extract_flatten(self):
        """Test JSON flattening"""
        json_file = os.path.join(self.temp_dir, 'test.json')
        data = {
            'user': {
                'name': 'Alice',
                'address': {
                    'city': 'NYC'
                }
            }
        }
        with open(json_file, 'w') as f:
            json.dump(data, f)
        
        result = self.extractor.extract_flatten(json_file)
        
        self.assertEqual(result['format'], 'json')
        self.assertTrue(result['flattened'])


class TestXMLExtractor(unittest.TestCase):
    """Test XMLExtractor class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.extractor = XMLExtractor()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_extract_with_namespace(self):
        """Test XML extraction with namespace"""
        xml_file = os.path.join(self.temp_dir, 'test.xml')
        xml_content = '''<?xml version="1.0"?>
<root>
    <item>Test</item>
</root>'''
        with open(xml_file, 'w') as f:
            f.write(xml_content)
        
        result = self.extractor.extract_with_namespace(xml_file)
        
        self.assertEqual(result['format'], 'xml')
        self.assertEqual(result['root_tag'], 'root')


class TestTextExtractor(unittest.TestCase):
    """Test TextExtractor class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.extractor = TextExtractor()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_extract_keywords(self):
        """Test keyword extraction"""
        text_file = os.path.join(self.temp_dir, 'test.txt')
        with open(text_file, 'w') as f:
            f.write('The quick brown fox jumps over the lazy dog.\n')
            f.write('The fox is quick and clever.\n')
        
        result = self.extractor.extract_keywords(
            text_file,
            keywords=['fox', 'quick']
        )
        
        self.assertEqual(result['format'], 'text')
        self.assertGreater(result['total_occurrences'], 0)


if __name__ == '__main__':
    unittest.main()
