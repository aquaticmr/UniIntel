"""
Data validation module for extracted university data
"""

from typing import Any, Dict
from ..utils.logger import Logger


class DataValidator:
    """Validator for university data extraction"""
    
    def __init__(self):
        """Initialize the validator"""
        self.logger = Logger.get_instance()
        self.validators = {
            'general': self._validate_general,
            'courses': self._validate_courses,
            'faculty': self._validate_faculty,
            'admissions': self._validate_admissions,
            'news': self._validate_news
        }
    
    def validate(self, data: Dict[str, Any], data_type: str = 'general') -> bool:
        """
        Validate extracted data based on type
        
        Args:
            data: Data dictionary to validate
            data_type: Type of data (general, courses, faculty, admissions, news)
            
        Returns:
            True if valid, False otherwise
        """
        data_type = data_type.lower()
        
        if data_type not in self.validators:
            self.logger.warning(f"Unknown data type for validation: {data_type}")
            return True
        
        try:
            is_valid = self.validators[data_type](data)
            if not is_valid:
                self.logger.warning(f"Validation failed for {data_type} data")
            return is_valid
        except Exception as e:
            self.logger.error(f"Validation error: {str(e)}")
            return False
    
    def _validate_general(self, data: Dict[str, Any]) -> bool:
        """Validate general university information"""
        required_fields = ['university_name']
        
        # Check required fields
        for field in required_fields:
            if field not in data or not data[field]:
                self.logger.warning(f"Missing required field: {field}")
                return False
        
        # Check data types
        if 'university_name' in data and not isinstance(data['university_name'], str):
            self.logger.warning("University name should be string")
            return False
        
        if 'links' in data and not isinstance(data['links'], list):
            self.logger.warning("Links should be list")
            return False
        
        return True
    
    def _validate_courses(self, data: Dict[str, Any]) -> bool:
        """Validate courses data"""
        if 'courses' not in data:
            self.logger.warning("Missing courses field")
            return False
        
        if not isinstance(data['courses'], list):
            self.logger.warning("Courses should be list")
            return False
        
        # Validate course structure
        for course in data['courses']:
            if not isinstance(course, dict):
                self.logger.warning("Each course should be dictionary")
                return False
            
            # At least title or code should exist
            if 'title' not in course and 'code' not in course:
                self.logger.warning("Course missing title or code")
                return False
        
        return True
    
    def _validate_faculty(self, data: Dict[str, Any]) -> bool:
        """Validate faculty data"""
        if 'faculty_members' not in data:
            self.logger.warning("Missing faculty_members field")
            return False
        
        if not isinstance(data['faculty_members'], list):
            self.logger.warning("Faculty members should be list")
            return False
        
        # Validate faculty structure
        for member in data['faculty_members']:
            if not isinstance(member, dict):
                self.logger.warning("Each faculty member should be dictionary")
                return False
            
            # At least name should exist
            if 'name' not in member or not member['name']:
                self.logger.warning("Faculty member missing name")
                return False
        
        return True
    
    def _validate_admissions(self, data: Dict[str, Any]) -> bool:
        """Validate admissions data"""
        required_fields = ['requirements', 'deadlines', 'contact']
        
        for field in required_fields:
            if field not in data:
                self.logger.warning(f"Missing admissions field: {field}")
                return False
        
        # Check data types
        if not isinstance(data['requirements'], list):
            self.logger.warning("Requirements should be list")
            return False
        
        if not isinstance(data['deadlines'], list):
            self.logger.warning("Deadlines should be list")
            return False
        
        if not isinstance(data['contact'], dict):
            self.logger.warning("Contact should be dictionary")
            return False
        
        return True
    
    def _validate_news(self, data: Dict[str, Any]) -> bool:
        """Validate news/announcements data"""
        if 'news' not in data:
            self.logger.warning("Missing news field")
            return False
        
        if not isinstance(data['news'], list):
            self.logger.warning("News should be list")
            return False
        
        # Validate news structure
        for item in data['news']:
            if not isinstance(item, dict):
                self.logger.warning("Each news item should be dictionary")
                return False
            
            # At least title should exist
            if 'title' not in item or not item['title']:
                self.logger.warning("News item missing title")
                return False
        
        return True

