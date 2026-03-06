# University Data Extractor - Quick Start Guide

## Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Verify installation:**
```bash
python -m src.main list-types
```

You should see:
```
Available Data Extraction Types:
  general      - University name, description, links, contact info
  courses      - Course information (code, title, credits)
  faculty      - Faculty member information (name, title, email, dept)
  admissions   - Admissions info (requirements, deadlines, contact)
  news         - News and announcements
```

---

## Basic Usage

### 1. Extract General Information

Extract basic university information (name, links, contact):

```bash
python -m src.main extract \
    --url https://www.mit.edu \
    --type general \
    --output mit_info.json
```

**Output Structure:**
```json
{
  "status": "success",
  "source_url": "https://www.mit.edu",
  "data_type": "general",
  "data": {
    "university_name": "MIT - Massachusetts Institute of Technology",
    "links": [...],
    "contact_info": {...}
  },
  "extracted_at": "2026-03-06T12:56:18.757677"
}
```

### 2. Extract Course Information

Extract course listings with codes, credits, and prerequisites:

```bash
python -m src.main extract \
    --url https://www.mit.edu \
    --type courses \
    --output courses.json \
    --validate
```

### 3. Extract Faculty Information

Extract faculty directory with names, titles, emails, departments:

```bash
python -m src.main extract \
    --url https://www.harvard.edu \
    --type faculty \
    --output faculty.json
```

### 4. Extract Admissions Information

Extract admissions requirements, deadlines, and test scores:

```bash
python -m src.main extract \
    --url https://www.stanford.edu \
    --type admissions \
    --output admissions.json
```

### 5. Extract News

Extract news articles and announcements:

```bash
python -m src.main extract \
    --url https://www.yale.edu \
    --type news \
    --output news.json
```

---

## Batch Processing

### Extract from Multiple Universities

Create a file `universities.txt`:
```
https://www.mit.edu
https://www.stanford.edu
https://www.harvard.edu
https://www.yale.edu
https://www.princeton.edu
```

Then run batch extraction:

```bash
python -m src.main batch \
    --urls universities.txt \
    --type general \
    --output-dir results/
```

This creates:
```
results/
├── mit_edu_general.json
├── stanford_edu_general.json
├── harvard_edu_general.json
├── yale_edu_general.json
└── princeton_edu_general.json
```

---

## Advanced Usage

### Extract with Validation

Enable validation to check data quality:

```bash
python -m src.main extract \
    --url https://www.mit.edu \
    --type courses \
    --output courses.json \
    --validate
```

The output will include a `validated: true/false` field.

### Custom Output Directory

For batch operations, specify output directory:

```bash
python -m src.main batch \
    --urls universities.txt \
    --type faculty \
    --output-dir ./extracted_data/faculty/
```

---

## Programmatic Usage (Python)

### Example 1: Single URL Extraction

```python
from src.core.extractor import DataExtractor

# Create extractor
extractor = DataExtractor()

# Extract data
result = extractor.extract(
    url="https://www.mit.edu",
    data_type="courses",
    validate=True
)

# Access extracted data
if result['status'] == 'success':
    courses = result['data']['courses']
    print(f"Found {len(courses)} courses")
    
    for course in courses:
        print(f"  {course['code']}: {course['title']}")
```

### Example 2: Batch Extraction

```python
from src.core.extractor import DataExtractor

extractor = DataExtractor()

urls = [
    "https://www.mit.edu",
    "https://www.stanford.edu",
    "https://www.harvard.edu"
]

# Batch extract
results = extractor.batch_extract(
    urls=urls,
    data_type="general",
    output_dir="./results/"
)

print(f"Processed {len(results)} URLs")
for url, result in results.items():
    print(f"  {url}: {result['status']}")
```

### Example 3: Using Specialized Extractors

```python
from src.extractors.course_extractor import CourseExtractor
from src.extractors.faculty_extractor import FacultyExtractor
import requests
from bs4 import BeautifulSoup

# Fetch HTML
response = requests.get("https://www.mit.edu")
html = response.text

# Extract courses
courses = CourseExtractor.extract_courses(html)
print(f"Courses: {len(courses)}")

# Extract courses by department
cs_courses = CourseExtractor.extract_with_filter(html, department="Computer Science")
print(f"CS Courses: {len(cs_courses)}")

# Extract faculty
faculty = FacultyExtractor.extract_faculty(html)
print(f"Faculty: {len(faculty)}")

# Extract faculty by department
eng_faculty = FacultyExtractor.extract_by_department(html, "Engineering")
print(f"Engineering Faculty: {len(eng_faculty)}")
```

### Example 4: Manual HTML Parsing

```python
from src.core.parser import DataParser
import requests

# Fetch and parse
response = requests.get("https://www.mit.edu")
html = response.text

parser = DataParser()
data = parser.parse(html, data_type="general")

# Access parsed data
print(f"University: {data['data']['university_name']}")
print(f"Links: {len(data['data']['links'])}")
print(f"Contact: {data['data']['contact_info']}")
```

---

## Command Reference

### Extract Command
```bash
python -m src.main extract [OPTIONS]

Options:
  --url URL              University URL to extract from (required)
  --type TYPE           Data type: general, courses, faculty, admissions, news
  --output FILE         Output JSON file (optional)
  --validate            Enable data validation (optional)
```

### Batch Command
```bash
python -m src.main batch [OPTIONS]

Options:
  --urls FILE           Text file with URLs (one per line) (required)
  --type TYPE           Data type: general, courses, faculty, admissions, news
  --output-dir DIR      Output directory (optional)
```

### List-Types Command
```bash
python -m src.main list-types

Shows all available extraction data types with descriptions
```

---

## Output Examples

### General Data Output
```json
{
  "status": "success",
  "source_url": "https://www.mit.edu",
  "data_type": "general",
  "validated": true,
  "data": {
    "university_name": "MIT - Massachusetts Institute of Technology",
    "description": "...",
    "main_heading": "Massachusetts Institute of Technology",
    "content_preview": "...",
    "links": [
      {
        "text": "Education",
        "url": "/education"
      }
    ],
    "contact_info": {
      "info": "77 Massachusetts Avenue, Cambridge, MA, USA"
    }
  },
  "extracted_at": "2026-03-06T12:56:18.757677"
}
```

### Courses Data Output
```json
{
  "status": "success",
  "data_type": "courses",
  "validated": true,
  "data": {
    "courses": [
      {
        "code": "CS101",
        "title": "Introduction to Computer Science",
        "credits": "3",
        "prerequisites": "None",
        "description": "...",
        "department": "Computer Science"
      }
    ],
    "total_courses": 1
  },
  "extracted_at": "2026-03-06T12:56:18.757677"
}
```

### Faculty Data Output
```json
{
  "status": "success",
  "data_type": "faculty",
  "validated": true,
  "data": {
    "faculty_members": [
      {
        "name": "Dr. John Smith",
        "title": "Professor",
        "email": "jsmith@mit.edu",
        "department": "Electrical Engineering",
        "phone": "(617) 253-0000",
        "office": "Building 13, Room 2000"
      }
    ],
    "total_faculty": 1
  },
  "extracted_at": "2026-03-06T12:56:18.757677"
}
```

---

## Troubleshooting

### Connection Issues
```bash
# If you get connection timeout errors, the website may be slow
# The default timeout is 10 seconds
python -m src.main extract --url https://slow-website.edu --type general
```

### Empty Results
- Verify the URL is correct and accessible
- Check if the website is JavaScript-rendered (not supported)
- Verify internet connection
- Check logs for detailed error messages

### Validation Failures
- Some university websites have non-standard structures
- The `--validate` flag will warn about missing or incomplete data
- Data is still extracted even if validation fails
- Check the JSON output for what was extracted

### Import Errors
```bash
# Ensure all dependencies are installed
pip install -r requirements.txt

# Verify the installation
python -c "import requests; import bs4; print('OK')"
```

---

## Tips & Tricks

### 1. Extract Multiple Data Types from One URL
```bash
# General info
python -m src.main extract --url https://www.mit.edu --type general -o general.json

# Courses
python -m src.main extract --url https://www.mit.edu --type courses -o courses.json

# Faculty
python -m src.main extract --url https://www.mit.edu --type faculty -o faculty.json
```

### 2. Process Large University Lists
Create `universities.txt` with 100+ URLs, then:
```bash
python -m src.main batch --urls universities.txt --type general --output-dir results/
```

### 3. Extract to Specific Directory
```bash
python -m src.main batch --urls list.txt --type courses --output-dir /path/to/output/
```

### 4. Validate Extraction Quality
```bash
# Extract with validation enabled
python -m src.main extract --url https://www.mit.edu --type courses --output courses.json --validate
```

---

## Performance Notes

- **Single URL**: 2-5 seconds
- **Batch of 10 URLs**: ~30-50 seconds
- **Batch of 100 URLs**: ~5-10 minutes
- **Memory**: < 100MB for typical operations
- **CPU**: Minimal utilization (< 5%)

---

## Need Help?

- Check [README.md](README.md) for detailed documentation
- Review [BUILD_SUMMARY.md](BUILD_SUMMARY.md) for technical details
- Check [PROJECT_COMPLETION_REPORT.md](PROJECT_COMPLETION_REPORT.md) for test results

---

## Version

**University Data Extractor v2.0.0**
**Last Updated**: March 6, 2026
