"""Logging utility module"""

import logging
import sys
from typing import Optional


class Logger:
    """Custom logger wrapper"""
    
    _loggers = {}
    _initialized = False
    _instance = None
    
    def __init__(self, name: str = "uni_extractor"):
        """
        Initialize logger
        
        Args:
            name: Logger name
        """
        if not Logger._initialized:
            Logger._setup_logging()
            Logger._initialized = True
        
        self.logger = Logger._loggers.get(name, self._create_logger(name))
    
    @classmethod
    def get_instance(cls, name: str = "uni_extractor"):
        """
        Get singleton logger instance
        
        Args:
            name: Logger name
            
        Returns:
            Logger instance
        """
        if cls._instance is None:
            cls._instance = cls(name)
        return cls._instance
    
    @staticmethod
    def _setup_logging():
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(sys.stdout),
            ]
        )
    
    @staticmethod
    def _create_logger(name: str) -> logging.Logger:
        """Create and cache a logger"""
        logger = logging.getLogger(name)
        Logger._loggers[name] = logger
        return logger
    
    def info(self, message: str):
        """Log info message"""
        self.logger.info(message)
    
    def warning(self, message: str):
        """Log warning message"""
        self.logger.warning(message)
    
    def error(self, message: str):
        """Log error message"""
        self.logger.error(message)
    
    def debug(self, message: str):
        """Log debug message"""
        self.logger.debug(message)
