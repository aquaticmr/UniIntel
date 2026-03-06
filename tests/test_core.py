"""Unit tests for data extractor core module"""

import unittest
import os
import json
import tempfile
from src.core.extractor import DataExtractor
from src.core.parser import DataParser
from src.core.validator import DataValidator


class TestDataExtractor(unittest.TestCase):
    """Test DataExtractor class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.extractor = DataExtractor()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_extractor_initialization(self):
        """Test extractor initialization"""
        self.assertIsNotNone(self.extractor.config)
        self.assertIsNotNone(self.extractor.logger)
        self.assertIsNotNone(self.extractor.parser)
        self.assertIsNotNone(self.extractor.validator)
    
    def test_extract_csv(self):
        """Test CSV extraction"""
        # Create sample CSV file
        csv_file = os.path.join(self.temp_dir, 'test.csv')
        with open(csv_file, 'w') as f:
            f.write('name,age,city\n')
            f.write('Alice,30,New York\n')
            f.write('Bob,25,Los Angeles\n')
        
        result = self.extractor.extract(csv_file, 'csv', validate=True)
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['format'], 'csv')
        self.assertIn('data', result)
    
    def test_extract_json(self):
        """Test JSON extraction"""
        # Create sample JSON file
        json_file = os.path.join(self.temp_dir, 'test.json')
        data = [
            {'id': 1, 'name': 'Alice'},
            {'id': 2, 'name': 'Bob'}
        ]
        with open(json_file, 'w') as f:
            json.dump(data, f)
        
        result = self.extractor.extract(json_file, 'json', validate=True)
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['format'], 'json')


class TestDataParser(unittest.TestCase):
    """Test DataParser class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.parser = DataParser()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_parser_initialization(self):
        """Test parser initialization"""
        self.assertIn('csv', self.parser.parsers)
        self.assertIn('json', self.parser.parsers)
        self.assertIn('xml', self.parser.parsers)
        self.assertIn('text', self.parser.parsers)
    
    def test_parse_csv(self):
        """Test CSV parsing"""
        csv_file = os.path.join(self.temp_dir, 'test.csv')
        with open(csv_file, 'w') as f:
            f.write('col1,col2\n')
            f.write('val1,val2\n')
        
        result = self.parser.parse(csv_file, 'csv')
        
        self.assertEqual(result['format'], 'csv')
        self.assertEqual(result['headers'], ['col1', 'col2'])
        self.assertEqual(len(result['rows']), 1)


class TestDataValidator(unittest.TestCase):
    """Test DataValidator class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.validator = DataValidator()
    
    def test_validate_csv(self):
        """Test CSV validation"""
        data = {
            'format': 'csv',
            'headers': ['col1', 'col2'],
            'rows': [{'col1': 'val1', 'col2': 'val2'}]
        }
        
        result = self.validator.validate(data, 'csv')
        self.assertTrue(result)
    
    def test_validate_json(self):
        """Test JSON validation"""
        data = {
            'format': 'json',
            'data': [1, 2, 3],
            'is_array': True
        }
        
        result = self.validator.validate(data, 'json')
        self.assertTrue(result)


if __name__ == '__main__':
    unittest.main()
