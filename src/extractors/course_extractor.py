"""
University course extraction specialized module
"""

from bs4 import BeautifulSoup
import re
from typing import Dict, List, Any, Optional


class CourseExtractor:
    """Specialized extractor for course information"""
    
    @staticmethod
    def extract_courses(html_content: str) -> List[Dict[str, Any]]:
        """
        Extract course listings from university website
        
        Args:
            html_content: HTML content string
            
        Returns:
            List of course dictionaries
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        courses = []
        
        # Strategy 1: Look for elements with course-related classes
        course_selectors = [
            {'class': re.compile(r'course', re.I)},
            {'class': re.compile(r'class-', re.I)},
            {'class': re.compile(r'subject-', re.I)},
        ]
        
        found_courses = set()
        
        for selector in course_selectors:
            elements = soup.find_all(['div', 'article', 'li', 'tr'], attrs=selector)
            
            for element in elements:
                course = CourseExtractor._parse_course_element(element)
                if course and course['code'] not in found_courses:
                    courses.append(course)
                    found_courses.add(course['code'])
        
        # Strategy 2: Look for course code patterns
        if not courses:
            courses = CourseExtractor._extract_by_pattern(soup)
        
        return courses
    
    @staticmethod
    def extract_with_filter(html_content: str, department: Optional[str] = None, 
                           level: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Extract courses with filtering options
        
        Args:
            html_content: HTML content
            department: Filter by department (optional)
            level: Filter by level (100, 200, 300, 400, etc.)
            
        Returns:
            Filtered list of courses
        """
        courses = CourseExtractor.extract_courses(html_content)
        
        if department:
            courses = [c for c in courses if department.lower() in c.get('department', '').lower()]
        
        if level:
            courses = [c for c in courses if c.get('level') == level]
        
        return courses
    
    @staticmethod
    def _parse_course_element(element) -> Optional[Dict[str, Any]]:
        """Parse a single course element"""
        course = {'code': '', 'title': '', 'credits': ''}
        
        # Extract course code (e.g., CS101, MATH250)
        code_match = re.search(r'[A-Z]{2,5}\s*\d{3,4}', element.get_text())
        if code_match:
            course['code'] = code_match.group(0).replace(' ', '')
        else:
            return None
        
        # Extract title
        title_patterns = [
            element.find(re.compile(r'^h[2-6]$')),
            element.find('strong'),
            element.find(class_=re.compile(r'title|name', re.I))
        ]
        
        for pattern in title_patterns:
            if pattern:
                course['title'] = pattern.get_text().strip()
                break
        
        # Extract credits
        credits_match = re.search(r'(\d+)\s*(?:credit|unit|hr)', element.get_text(), re.I)
        if credits_match:
            course['credits'] = credits_match.group(1)
        
        # Extract description
        desc_elem = element.find(class_=re.compile(r'description|desc', re.I))
        if desc_elem:
            course['description'] = desc_elem.get_text().strip()[:300]
        
        # Extract prerequisites
        prereq_match = re.search(r'(?:prerequisite|require)[s]?:\s*(.+?)(?:\.|$)', 
                               element.get_text(), re.I)
        if prereq_match:
            course['prerequisites'] = prereq_match.group(1).strip()
        
        return course if course['code'] else None
    
    @staticmethod
    def _extract_by_pattern(soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract courses by looking for code patterns in text"""
        courses = []
        found_codes = set()
        
        # Find all course code patterns in the page
        text = soup.get_text()
        code_pattern = r'([A-Z]{2,5})\s*(\d{3,4})(?:\s*[-–]\s*(.+?))?(?:\.|,|;|$)'
        
        for match in re.finditer(code_pattern, text):
            code = f"{match.group(1)}{match.group(2)}"
            
            if code not in found_codes:
                course = {
                    'code': code,
                    'department': match.group(1),
                    'title': match.group(3).strip() if match.group(3) else '',
                }
                courses.append(course)
                found_codes.add(code)
        
        return courses[:100]  # Limit to prevent spam
