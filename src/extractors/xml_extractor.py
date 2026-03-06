"""XML format specialized extractor"""

import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional
from ..utils.logger import Logger


class XMLExtractor:
    """Specialized extractor for XML files"""
    
    def __init__(self):
        """Initialize XML extractor"""
        self.logger = Logger(__name__)
    
    def extract_with_namespace(
        self,
        file_path: str,
        namespaces: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Extract XML with namespace support
        
        Args:
            file_path: Path to XML file
            namespaces: Namespace mapping
            
        Returns:
            Extracted data with namespace information
        """
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        return {
            "format": "xml",
            "root_tag": root.tag,
            "namespaces": namespaces or {},
            "data": self._element_to_dict(root),
            "element_count": self._count_elements(root)
        }
    
    def extract_xpath(
        self,
        file_path: str,
        xpath_queries: Dict[str, str]
    ) -> Dict[str, Any]:
        """
        Extract XML using XPath expressions
        
        Args:
            file_path: Path to XML file
            xpath_queries: Dictionary of query names and XPath expressions
            
        Returns:
            Extracted data from XPath queries
        """
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        results = {}
        for query_name, xpath in xpath_queries.items():
            try:
                elements = root.findall(xpath)
                results[query_name] = [self._element_to_dict(elem) for elem in elements]
            except Exception as e:
                self.logger.error(f"XPath query failed for {query_name}: {str(e)}")
                results[query_name] = []
        
        return {
            "format": "xml",
            "xpath_queries": xpath_queries,
            "results": results
        }
    
    def extract_attributes(
        self,
        file_path: str,
        element_path: str = "."
    ) -> Dict[str, Any]:
        """
        Extract attributes from XML elements
        
        Args:
            file_path: Path to XML file
            element_path: XPath to target elements
            
        Returns:
            Extracted attributes
        """
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        elements = root.findall(element_path) if element_path != "." else [root]
        
        attributes_list = []
        for element in elements:
            if element.attrib:
                attributes_list.append({
                    "tag": element.tag,
                    "attributes": element.attrib,
                    "text": element.text.strip() if element.text else ""
                })
        
        return {
            "format": "xml",
            "element_path": element_path,
            "elements_found": len(attributes_list),
            "attributes": attributes_list
        }
    
    def _element_to_dict(self, element) -> Dict:
        """Recursively convert XML element to dictionary"""
        result = {}
        
        if element.attrib:
            result['@attributes'] = element.attrib
        
        if element.text and element.text.strip():
            result['#text'] = element.text.strip()
        
        for child in element:
            child_data = self._element_to_dict(child)
            if child.tag in result:
                if not isinstance(result[child.tag], list):
                    result[child.tag] = [result[child.tag]]
                result[child.tag].append(child_data)
            else:
                result[child.tag] = child_data
        
        return result if result else None
    
    def _count_elements(self, element) -> int:
        """Count total elements in XML tree"""
        count = 1
        for child in element:
            count += self._count_elements(child)
        return count
