"""
University faculty extraction specialized module
"""

from bs4 import BeautifulSoup
import re
from typing import Dict, List, Any, Optional


class FacultyExtractor:
    """Specialized extractor for faculty information"""
    
    @staticmethod
    def extract_faculty(html_content: str) -> List[Dict[str, Any]]:
        """
        Extract faculty listing from university website
        
        Args:
            html_content: HTML content string
            
        Returns:
            List of faculty dictionaries
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        faculty_list = []
        
        # Look for elements with faculty-related classes
        faculty_selectors = [
            {'class': re.compile(r'faculty|professor', re.I)},
            {'class': re.compile(r'staff|member', re.I)},
            {'class': re.compile(r'instructor|staff-', re.I)},
        ]
        
        found_emails = set()
        
        for selector in faculty_selectors:
            elements = soup.find_all(['div', 'article', 'li', 'tr'], attrs=selector)
            
            for element in elements:
                faculty = FacultyExtractor._parse_faculty_element(element)
                if faculty and faculty['email'] not in found_emails:
                    faculty_list.append(faculty)
                    found_emails.add(faculty['email'])
        
        # Strategy 2: Find by email pattern
        if not faculty_list:
            faculty_list = FacultyExtractor._extract_by_email(soup)
        
        return faculty_list
    
    @staticmethod
    def extract_by_department(html_content: str, department: str) -> List[Dict[str, Any]]:
        """
        Extract faculty filtered by department
        
        Args:
            html_content: HTML content
            department: Department name to filter by
            
        Returns:
            List of faculty in specified department
        """
        all_faculty = FacultyExtractor.extract_faculty(html_content)
        return [f for f in all_faculty if department.lower() in f.get('department', '').lower()]
    
    @staticmethod
    def _parse_faculty_element(element) -> Optional[Dict[str, Any]]:
        """Parse a single faculty element"""
        faculty = {
            'name': '',
            'title': '',
            'email': '',
            'department': '',
            'phone': '',
            'office': ''
        }
        
        # Extract email (best identifier)
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', element.get_text())
        if not email_match:
            return None
        
        faculty['email'] = email_match.group(0)
        
        # Extract name
        name_patterns = [
            element.find(re.compile(r'^h[2-4]$')),
            element.find('strong'),
            element.find(class_=re.compile(r'name', re.I))
        ]
        
        for pattern in name_patterns:
            if pattern:
                faculty['name'] = pattern.get_text().strip()
                break
        
        # Extract title/position
        title_elem = element.find(class_=re.compile(r'title|position', re.I))
        if title_elem:
            faculty['title'] = title_elem.get_text().strip()
        else:
            # Try to find title by pattern
            title_match = re.search(r'(?:Professor|Doctor|Dr\.|Ph\.D|Ph.D\.)\s+(.+?)(?:\n|,)', 
                                   element.get_text(), re.I)
            if title_match:
                faculty['title'] = title_match.group(0).strip()
        
        # Extract department
        dept_elem = element.find(class_=re.compile(r'department|dept', re.I))
        if dept_elem:
            faculty['department'] = dept_elem.get_text().strip()
        
        # Extract phone
        phone_match = re.search(r'\b\(?(\d{3})\)?[-.\s]?(\d{3})[-.\s]?(\d{4})\b', 
                               element.get_text())
        if phone_match:
            faculty['phone'] = phone_match.group(0)
        
        # Extract office
        office_match = re.search(r'(?:Office|Room|Bldg)[:\s]+([A-Za-z0-9\-\s]+?)(?:\n|,|$)', 
                                element.get_text(), re.I)
        if office_match:
            faculty['office'] = office_match.group(1).strip()
        
        return faculty if faculty['name'] else None
    
    @staticmethod
    def _extract_by_email(soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract faculty by finding email patterns"""
        faculty_list = []
        found_emails = set()
        
        # Find all email addresses
        email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
        
        for email_match in re.finditer(email_pattern, soup.get_text()):
            email = email_match.group(0)
            
            if email not in found_emails and 'noreply' not in email.lower():
                # Try to find name near email
                full_text = soup.get_text()
                email_index = full_text.find(email)
                context = full_text[max(0, email_index-200):email_index+200]
                
                # Extract name from context
                name_patterns = re.findall(r'\b([A-Z][a-z]+\s+[A-Z][a-z]+)\b', context)
                
                faculty = {
                    'email': email,
                    'name': name_patterns[-1] if name_patterns else 'Unknown',
                    'title': '',
                    'department': '',
                    'phone': '',
                    'office': ''
                }
                
                faculty_list.append(faculty)
                found_emails.add(email)
        
        return faculty_list[:50]  # Limit to prevent spam
