"""
University website data extractor.
Fetches content from URLs and extracts structured university data.
"""

import requests
from typing import Any, Dict, List, Optional
from datetime import datetime
from urllib.parse import urljoin, urlparse
from .parser import DataParser
from .validator import DataValidator
from ..utils.logger import Logger
from ..utils.config import Config
import json


class DataExtractor:
    """
    Universal data extractor for university websites.
    Fetches content from URLs and extracts structured data.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the data extractor
        
        Args:
            config_path: Path to configuration file
        """
        self.config = Config(config_path)
        self.logger = Logger.get_instance()
        self.parser = DataParser()
        self.validator = DataValidator()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'UniversityDataExtractor/1.0 (Educational Research)'
        })
        self.logger.info("UniversityDataExtractor initialized")
    
    def extract(
        self,
        url: str,
        data_type: str = 'general',
        output_file: Optional[str] = None,
        validate: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Extract data from a single university website URL
        
        Args:
            url: University website URL to extract from
            data_type: Type of data (general, courses, faculty, admissions, news)
            output_file: Optional path to save results
            validate: Whether to validate extracted data
            **kwargs: Additional extraction arguments
            
        Returns:
            Dictionary containing extracted data and metadata
        """
        try:
            self.logger.info(f"Extracting {data_type} data from {url}")
            
            # Fetch the website content
            content = self._fetch_url(url)
            if not content:
                raise ValueError(f"Failed to fetch content from {url}")
            
            # Parse the content
            parsed_data = self.parser.parse(content, data_type, **kwargs)
            
            # Validate if requested
            if validate:
                is_valid = self.validator.validate(parsed_data, data_type)
                if not is_valid:
                    self.logger.warning("Validation warnings for extracted data")
            
            # Save output if specified
            if output_file:
                self._save_output(parsed_data, output_file)
            
            return {
                "status": "success",
                "source_url": url,
                "data_type": data_type,
                "data": parsed_data,
                "validated": validate,
                "extracted_at": datetime.now().isoformat()
            }
        
        except Exception as e:
            self.logger.error(f"Extraction failed: {str(e)}")
            return {
                "status": "error",
                "source_url": url,
                "error": str(e)
            }
    
    def batch_extract(
        self,
        urls: List[str],
        data_type: str = 'general',
        output_dir: Optional[str] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Extract data from multiple university website URLs
        
        Args:
            urls: List of university website URLs
            data_type: Type of data to extract
            output_dir: Optional directory to save results
            **kwargs: Additional extraction arguments
            
        Returns:
            List of extraction results
        """
        results = []
        
        for idx, url in enumerate(urls):
            self.logger.info(f"Processing URL {idx + 1}/{len(urls)}: {url}")
            
            output_file = None
            if output_dir:
                import os
                os.makedirs(output_dir, exist_ok=True)
                domain = urlparse(url).netloc.replace('www.', '').replace('.', '_')
                output_file = os.path.join(output_dir, f"{domain}_{data_type}.json")
            
            result = self.extract(url, data_type, output_file, **kwargs)
            results.append(result)
        
        return results
    
    def _fetch_url(self, url: str, timeout: int = 10) -> Optional[str]:
        """
        Fetch HTML content from a URL with error handling
        
        Args:
            url: URL to fetch
            timeout: Request timeout in seconds
            
        Returns:
            HTML content or None if fetch fails
        """
        try:
            # Validate URL format
            if not self._is_valid_url(url):
                raise ValueError(f"Invalid URL format: {url}")
            
            response = self.session.get(url, timeout=timeout, allow_redirects=True)
            response.raise_for_status()
            
            # Check content type
            content_type = response.headers.get('content-type', '').lower()
            if 'text/html' not in content_type:
                self.logger.warning(f"Unexpected content type: {content_type}")
            
            return response.text
        
        except requests.RequestException as e:
            self.logger.error(f"Request error fetching {url}: {str(e)}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error fetching {url}: {str(e)}")
            return None
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid format"""
        try:
            result = urlparse(url)
            return all([result.scheme in ['http', 'https'], result.netloc])
        except:
            return False
    
    def _save_output(self, data: Dict[str, Any], output_file: str) -> None:
        """Save extracted data to output file"""
        import os
        os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Output saved to {output_file}")
