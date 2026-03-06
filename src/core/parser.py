"""
HTML and university data parsing module
"""

from bs4 import BeautifulSoup
import re
from typing import Any, Dict, List, Optional
from ..utils.logger import Logger


class DataParser:
    """Parser for university website HTML content"""
    
    def __init__(self):
        """Initialize the HTML parser"""
        self.logger = Logger.get_instance()
        self.parsers = {
            'general': self._parse_general,
            'courses': self._parse_courses,
            'faculty': self._parse_faculty,
            'admissions': self._parse_admissions,
            'news': self._parse_news
        }
    
    def parse(
        self,
        html_content: str,
        data_type: str = 'general',
        **kwargs
    ) -> Dict[str, Any]:
        """
        Parse HTML content based on data type
        
        Args:
            html_content: HTML content string
            data_type: Type of data to extract (general, courses, faculty, admissions, news)
            **kwargs: Additional parsing arguments
            
        Returns:
            Parsed data as dictionary
        """
        data_type = data_type.lower()
        
        if data_type not in self.parsers:
            self.logger.warning(f"Unknown data type: {data_type}, using general parser")
            data_type = 'general'
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            self.logger.info(f"Parsing {data_type} data from HTML content")
            return self.parsers[data_type](soup, **kwargs)
        except Exception as e:
            self.logger.error(f"Error parsing HTML: {str(e)}")
            return {'error': str(e)}
    
    def _parse_general(self, soup: BeautifulSoup, **kwargs) -> Dict[str, Any]:
        """Extract general university information"""
        data = {}
        
        # Extract title (university name)
        title_tag = soup.find('title')
        data['university_name'] = title_tag.get_text().strip() if title_tag else 'Unknown'
        
        # Extract meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        data['description'] = meta_desc.get('content', '') if meta_desc else ''
        
        # Extract main heading
        h1_tag = soup.find('h1')
        data['main_heading'] = h1_tag.get_text().strip() if h1_tag else ''
        
        # Extract all text content (first 500 chars)
        body_text = soup.get_text()
        data['content_preview'] = ' '.join(body_text.split())[:500]
        
        # Extract links to important pages
        data['links'] = self._extract_links(soup)
        
        # Extract contact info
        data['contact_info'] = self._extract_contact_info(soup)
        
        return data
    
    def _parse_courses(self, soup: BeautifulSoup, **kwargs) -> Dict[str, Any]:
        """Extract course information"""
        courses = []
        
        # Look for common course patterns
        course_patterns = [
            soup.find_all('div', class_=re.compile(r'course', re.I)),
            soup.find_all('article', class_=re.compile(r'course', re.I)),
            soup.find_all('li', class_=re.compile(r'course', re.I)),
        ]
        
        for course_elements in course_patterns:
            if course_elements:
                for element in course_elements:
                    course_info = self._extract_course_info(element)
                    if course_info:
                        courses.append(course_info)
        
        return {
            'data_type': 'courses',
            'courses': courses,
            'total_courses': len(courses)
        }
    
    def _parse_faculty(self, soup: BeautifulSoup, **kwargs) -> Dict[str, Any]:
        """Extract faculty information"""
        faculty_list = []
        
        # Look for faculty patterns
        faculty_patterns = [
            soup.find_all('div', class_=re.compile(r'faculty|professor|staff', re.I)),
            soup.find_all('li', class_=re.compile(r'faculty|professor', re.I)),
        ]
        
        for faculty_elements in faculty_patterns:
            if faculty_elements:
                for element in faculty_elements:
                    faculty_info = self._extract_faculty_info(element)
                    if faculty_info:
                        faculty_list.append(faculty_info)
        
        return {
            'data_type': 'faculty',
            'faculty_members': faculty_list,
            'total_faculty': len(faculty_list)
        }
    
    def _parse_admissions(self, soup: BeautifulSoup, **kwargs) -> Dict[str, Any]:
        """Extract admissions information"""
        data = {
            'data_type': 'admissions',
            'requirements': [],
            'deadlines': [],
            'contact': {}
        }
        
        # Find requirements
        req_elements = soup.find_all(['ul', 'ol'], class_=re.compile(r'requirement|criteria', re.I))
        for req_element in req_elements:
            items = req_element.find_all('li')
            for item in items:
                data['requirements'].append(item.get_text().strip())
        
        # Find deadlines
        deadline_texts = soup.find_all(string=re.compile(r'deadline|date', re.I))
        for text in deadline_texts:
            parent = text.parent
            data['deadlines'].append(parent.get_text().strip()[:100])
        
        # Extract contact information
        data['contact'] = self._extract_contact_info(soup)
        
        return data
    
    def _parse_news(self, soup: BeautifulSoup, **kwargs) -> Dict[str, Any]:
        """Extract news/announcements"""
        news_items = []
        
        # Look for article patterns
        article_patterns = [
            soup.find_all('article'),
            soup.find_all('div', class_=re.compile(r'news|announcement|post', re.I)),
        ]
        
        for articles in article_patterns:
            if articles:
                for article in articles:
                    news_info = self._extract_news_info(article)
                    if news_info:
                        news_items.append(news_info)
        
        return {
            'data_type': 'news',
            'news': news_items,
            'total_news': len(news_items)
        }
    
    def _extract_course_info(self, element) -> Optional[Dict[str, Any]]:
        """Extract individual course information"""
        course = {}
        
        # Extract course code/number
        code_patterns = [
            element.find(class_=re.compile(r'code|number|id', re.I)),
            element.find('span', class_=re.compile(r'code', re.I))
        ]
        for code_elem in code_patterns:
            if code_elem:
                course['code'] = code_elem.get_text().strip()
                break
        
        # Extract course name/title
        title_patterns = [
            element.find('h2'),
            element.find('h3'),
            element.find(class_=re.compile(r'title|name', re.I))
        ]
        for title_elem in title_patterns:
            if title_elem:
                course['title'] = title_elem.get_text().strip()
                break
        
        # Extract description
        desc_elem = element.find(class_=re.compile(r'description|desc', re.I))
        if desc_elem:
            course['description'] = desc_elem.get_text().strip()[:200]
        
        # Extract credits
        credits_match = re.search(r'(\d+)\s*(?:credit|unit)', element.get_text(), re.I)
        if credits_match:
            course['credits'] = credits_match.group(1)
        
        return course if course else None
    
    def _extract_faculty_info(self, element) -> Optional[Dict[str, Any]]:
        """Extract individual faculty information"""
        faculty = {}
        
        # Extract name
        name_patterns = [
            element.find('h2'),
            element.find('h3'),
            element.find(class_=re.compile(r'name', re.I))
        ]
        for name_elem in name_patterns:
            if name_elem:
                faculty['name'] = name_elem.get_text().strip()
                break
        
        # Extract title/position
        title_elem = element.find(class_=re.compile(r'title|position', re.I))
        if title_elem:
            faculty['title'] = title_elem.get_text().strip()
        
        # Extract email
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', element.get_text())
        if email_match:
            faculty['email'] = email_match.group(0)
        
        # Extract department
        dept_elem = element.find(class_=re.compile(r'department', re.I))
        if dept_elem:
            faculty['department'] = dept_elem.get_text().strip()
        
        return faculty if faculty else None
    
    def _extract_news_info(self, element) -> Optional[Dict[str, Any]]:
        """Extract individual news item"""
        news = {}
        
        # Extract title
        title_patterns = [element.find('h2'), element.find('h3'), element.find('a')]
        for title_elem in title_patterns:
            if title_elem:
                news['title'] = title_elem.get_text().strip()
                if title_elem.name == 'a':
                    news['link'] = title_elem.get('href', '')
                break
        
        # Extract date
        date_match = re.search(r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}\b', 
                             element.get_text(), re.I)
        if date_match:
            news['date'] = date_match.group(0)
        
        # Extract content
        content_elem = element.find(class_=re.compile(r'content|description|excerpt', re.I))
        if content_elem:
            news['content'] = content_elem.get_text().strip()[:300]
        else:
            # Use first paragraph
            p_tag = element.find('p')
            if p_tag:
                news['content'] = p_tag.get_text().strip()[:300]
        
        return news if news else None
    
    def _extract_links(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract important links from page"""
        links = []
        
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            text = link.get_text().strip()
            
            # Filter out navigation clutter
            if text and len(text) > 2 and len(text) < 100:
                links.append({'text': text, 'url': href})
        
        return links[:20]  # Return top 20 links
    
    def _extract_contact_info(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract contact information"""
        contact = {}
        
        # Extract email
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', soup.get_text())
        if email_match:
            contact['email'] = email_match.group(0)
        
        # Extract phone
        phone_match = re.search(r'\b(?:\+\d{1,3}[-.\s]?)?\(?(\d{3})\)?[-.\s]?(\d{3})[-.\s]?(\d{4})\b', 
                               soup.get_text())
        if phone_match:
            contact['phone'] = phone_match.group(0)
        
        # Look for contact section
        contact_elem = soup.find(class_=re.compile(r'contact', re.I))
        if contact_elem:
            contact['info'] = contact_elem.get_text().strip()[:200]
        
        return contact

