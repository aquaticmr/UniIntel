"""
University admissions extraction specialized module
"""

from bs4 import BeautifulSoup
import re
from typing import Dict, List, Any


class AdmissionsExtractor:
    """Specialized extractor for admissions information"""
    
    @staticmethod
    def extract_admissions(html_content: str) -> Dict[str, Any]:
        """
        Extract admissions information from university website
        
        Args:
            html_content: HTML content string
            
        Returns:
            Dictionary with admissions information
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        
        return {
            'requirements': AdmissionsExtractor._extract_requirements(soup),
            'deadlines': AdmissionsExtractor._extract_deadlines(soup),
            'tuition': AdmissionsExtractor._extract_tuition(soup),
            'test_scores': AdmissionsExtractor._extract_test_scores(soup),
            'documents': AdmissionsExtractor._extract_required_documents(soup),
            'contact': AdmissionsExtractor._extract_contact(soup)
        }
    
    @staticmethod
    def _extract_requirements(soup: BeautifulSoup) -> List[str]:
        """Extract admission requirements"""
        requirements = []
        
        # Look for requirements sections
        req_patterns = [
            soup.find(class_=re.compile(r'requirement|criteria|qualif', re.I)),
            soup.find('h2', string=re.compile(r'requirement|criteria|qualif', re.I))
        ]
        
        for req_section in req_patterns:
            if req_section:
                # Find parent container
                container = req_section.find_parent(['div', 'section', 'article'])
                if not container:
                    container = req_section.parent
                
                # Extract list items
                list_items = container.find_all(['li', 'p'])
                for item in list_items[:10]:
                    text = item.get_text().strip()
                    if text and len(text) > 10:
                        requirements.append(text)
        
        return list(set(requirements))  # Remove duplicates
    
    @staticmethod
    def _extract_deadlines(soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract application deadlines"""
        deadlines = []
        
        # Date patterns
        date_pattern = r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4}\b'
        deadline_types = ['Early Decision', 'Early Action', 'Regular Decision', 'Rolling', 'Application']
        
        text = soup.get_text()
        
        for deadline_type in deadline_types:
            pattern = rf'{deadline_type}[:\s]*({date_pattern})'
            matches = re.finditer(pattern, text, re.I)
            
            for match in matches:
                deadlines.append({
                    'type': deadline_type,
                    'date': match.group(1)
                })
        
        return deadlines
    
    @staticmethod
    def _extract_tuition(soup: BeautifulSoup) -> Dict[str, str]:
        """Extract tuition information"""
        tuition = {}
        
        # Look for tuition sections
        tuition_elem = soup.find(class_=re.compile(r'tuition|cost|fee', re.I))
        
        if tuition_elem:
            text = tuition_elem.get_text()
            
            # Find currency amounts
            amounts = re.findall(r'\$[\d,]+(?:\.\d{2})?', text)
            
            # Categorize
            if 'resident' in text.lower():
                tuition['in_state'] = amounts[0] if amounts else 'Not specified'
            if 'non' in text.lower() or 'out' in text.lower():
                tuition['out_of_state'] = amounts[-1] if len(amounts) > 1 else amounts[0] if amounts else 'Not specified'
            if not tuition:
                tuition['total'] = amounts[0] if amounts else 'Not specified'
        
        return tuition
    
    @staticmethod
    def _extract_test_scores(soup: BeautifulSoup) -> Dict[str, str]:
        """Extract test score requirements"""
        scores = {}
        
        text = soup.get_text()
        
        # SAT pattern
        sat_match = re.search(r'SAT[:\s]+(\d+)(?:-|to)?(\d+)?', text, re.I)
        if sat_match:
            scores['SAT'] = f"{sat_match.group(1)}-{sat_match.group(2)}" if sat_match.group(2) else sat_match.group(1)
        
        # ACT pattern
        act_match = re.search(r'ACT[:\s]+(\d+)(?:-|to)?(\d+)?', text, re.I)
        if act_match:
            scores['ACT'] = f"{act_match.group(1)}-{act_match.group(2)}" if act_match.group(2) else act_match.group(1)
        
        # GPA pattern
        gpa_match = re.search(r'GPA[:\s]+(\d\.\d{1,2})', text, re.I)
        if gpa_match:
            scores['GPA'] = gpa_match.group(1)
        
        return scores
    
    @staticmethod
    def _extract_required_documents(soup: BeautifulSoup) -> List[str]:
        """Extract required documents for application"""
        documents = []
        
        doc_keywords = ['transcript', 'essay', 'letter of recommendation', 'application form',
                       'test score', 'resume', 'portfolio', 'writing sample']
        
        text = soup.get_text().lower()
        
        for doc in doc_keywords:
            if doc in text:
                documents.append(doc.title())
        
        return documents
    
    @staticmethod
    def _extract_contact(soup: BeautifulSoup) -> Dict[str, str]:
        """Extract admissions contact information"""
        contact = {}
        
        # Email
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.edu', soup.get_text())
        if email_match:
            contact['email'] = email_match.group(0)
        
        # Phone
        phone_match = re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', soup.get_text())
        if phone_match:
            contact['phone'] = phone_match.group(0)
        
        # Address
        address_elem = soup.find(class_=re.compile(r'address|location', re.I))
        if address_elem:
            contact['address'] = address_elem.get_text().strip()[:200]
        
        return contact
