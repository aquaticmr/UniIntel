"""Unit tests for utility modules"""

import unittest
import os
import tempfile
from src.utils.config import Config
from src.utils.logger import Logger


class TestConfig(unittest.TestCase):
    """Test Config class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_config_initialization(self):
        """Test config initialization"""
        config = Config()
        self.assertEqual(config.to_dict(), {})
    
    def test_config_set_get(self):
        """Test config set and get"""
        config = Config()
        config.set('database.host', 'localhost')
        
        result = config.get('database.host')
        self.assertEqual(result, 'localhost')
    
    def test_config_nested_keys(self):
        """Test nested key access"""
        config = Config()
        config.set('app.settings.debug', True)
        
        result = config.get('app.settings.debug')
        self.assertTrue(result)
    
    def test_config_default_value(self):
        """Test default value return"""
        config = Config()
        result = config.get('nonexistent.key', default='default_value')
        
        self.assertEqual(result, 'default_value')


class TestLogger(unittest.TestCase):
    """Test Logger class"""
    
    def test_logger_initialization(self):
        """Test logger initialization"""
        logger = Logger('test')
        self.assertIsNotNone(logger.logger)
    
    def test_logger_info(self):
        """Test logger info method"""
        logger = Logger('test')
        # Should not raise exception
        logger.info('Test message')
    
    def test_logger_warning(self):
        """Test logger warning method"""
        logger = Logger('test')
        # Should not raise exception
        logger.warning('Test warning')
    
    def test_logger_error(self):
        """Test logger error method"""
        logger = Logger('test')
        # Should not raise exception
        logger.error('Test error')
    
    def test_logger_debug(self):
        """Test logger debug method"""
        logger = Logger('test')
        # Should not raise exception
        logger.debug('Test debug')


if __name__ == '__main__':
    unittest.main()
