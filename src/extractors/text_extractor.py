"""Plain text format specialized extractor"""

import re
from typing import Any, Dict, List, Optional
from ..utils.logger import Logger


class TextExtractor:
    """Specialized extractor for plain text files"""
    
    def __init__(self):
        """Initialize text extractor"""
        self.logger = Logger(__name__)
    
    def extract_with_regex(
        self,
        file_path: str,
        patterns: Dict[str, str],
        encoding: str = 'utf-8'
    ) -> Dict[str, Any]:
        """
        Extract text using regex patterns
        
        Args:
            file_path: Path to text file
            patterns: Dictionary of pattern names and regex patterns
            encoding: File encoding
            
        Returns:
            Extracted matches
        """
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read()
        
        results = {}
        for pattern_name, pattern in patterns.items():
            try:
                matches = re.findall(pattern, content, re.MULTILINE | re.IGNORECASE)
                results[pattern_name] = matches
            except re.error as e:
                self.logger.error(f"Regex pattern error for {pattern_name}: {str(e)}")
                results[pattern_name] = []
        
        return {
            "format": "text",
            "patterns": patterns,
            "results": results,
            "total_matches": sum(len(matches) for matches in results.values())
        }
    
    def extract_sections(
        self,
        file_path: str,
        section_delimiter: str = "---",
        encoding: str = 'utf-8'
    ) -> Dict[str, Any]:
        """
        Extract text sections separated by delimiter
        
        Args:
            file_path: Path to text file
            section_delimiter: Delimiter between sections
            encoding: File encoding
            
        Returns:
            Extracted sections
        """
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read()
        
        sections = content.split(section_delimiter)
        sections = [s.strip() for s in sections if s.strip()]
        
        return {
            "format": "text",
            "section_delimiter": section_delimiter,
            "sections": sections,
            "section_count": len(sections),
            "average_section_length": sum(len(s) for s in sections) / len(sections) if sections else 0
        }
    
    def extract_lines_by_pattern(
        self,
        file_path: str,
        pattern: str,
        encoding: str = 'utf-8'
    ) -> Dict[str, Any]:
        """
        Extract lines matching a pattern
        
        Args:
            file_path: Path to text file
            pattern: Regex pattern to match lines
            encoding: File encoding
            
        Returns:
            Matching lines
        """
        matching_lines = []
        line_numbers = []
        
        try:
            regex = re.compile(pattern)
            with open(file_path, 'r', encoding=encoding) as f:
                for line_num, line in enumerate(f, 1):
                    if regex.search(line):
                        matching_lines.append(line.rstrip('\n'))
                        line_numbers.append(line_num)
        except re.error as e:
            self.logger.error(f"Regex pattern error: {str(e)}")
        
        return {
            "format": "text",
            "pattern": pattern,
            "matching_lines": matching_lines,
            "line_numbers": line_numbers,
            "match_count": len(matching_lines)
        }
    
    def extract_keywords(
        self,
        file_path: str,
        keywords: List[str],
        case_sensitive: bool = False,
        encoding: str = 'utf-8'
    ) -> Dict[str, Any]:
        """
        Extract keyword occurrences
        
        Args:
            file_path: Path to text file
            keywords: List of keywords to search
            case_sensitive: Whether search is case-sensitive
            encoding: File encoding
            
        Returns:
            Keyword occurrences
        """
        keyword_counts = {kw: 0 for kw in keywords}
        keyword_lines = {kw: [] for kw in keywords}
        
        with open(file_path, 'r', encoding=encoding) as f:
            for line_num, line in enumerate(f, 1):
                search_line = line if case_sensitive else line.lower()
                for keyword in keywords:
                    search_keyword = keyword if case_sensitive else keyword.lower()
                    if search_keyword in search_line:
                        keyword_counts[keyword] += search_line.count(search_keyword)
                        keyword_lines[keyword].append({
                            "line_number": line_num,
                            "line": line.rstrip('\n')
                        })
        
        return {
            "format": "text",
            "keywords": keywords,
            "case_sensitive": case_sensitive,
            "keyword_counts": keyword_counts,
            "keyword_lines": keyword_lines,
            "total_occurrences": sum(keyword_counts.values())
        }
