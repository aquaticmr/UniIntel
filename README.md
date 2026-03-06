# University Data Extractor

A **CPU-efficient, LLM-free web scraper** for extracting structured data from university websites.

## Overview

The University Data Extractor is a specialized tool designed to automatically extract, parse, and validate structured information from university websites. It provides intelligent extraction of multiple data types including courses, faculty information, admissions requirements, and news.

### Key Features

✓ **No LLM Dependencies** - CPU-efficient extraction using pattern matching and HTML parsing
✓ **Multiple Data Types** - Extract courses, faculty, admissions info, news, and general information
✓ **Batch Processing** - Process multiple university URLs simultaneously
✓ **Data Validation** - Automatic validation of extracted data
✓ **Structured Output** - JSON formatted extraction results
✓ **Error Handling** - Robust error handling for network and parsing issues

## Project Structure

```
src/
├── __init__.py
├── main.py                 # CLI entry point
├── core/
│   ├── __init__.py
│   ├── extractor.py       # Main extraction engine
│   ├── parser.py          # HTML parsing module
│   └── validator.py       # Data validation
├── extractors/
│   ├── __init__.py
│   ├── course_extractor.py      # Course extraction
│   ├── faculty_extractor.py      # Faculty extraction
│   └── admissions_extractor.py   # Admissions extraction
└── utils/
    ├── __init__.py
    ├── config.py          # Configuration management
    └── logger.py          # Logging system
```

### Prerequisites
- Python 3.8+
- pip

### Setup

1. Clone or download the project:
```bash
cd d:\Projects\NLP
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Dependencies

- `requests>=2.28.0` - HTTP client for fetching web pages
- `beautifulsoup4>=4.11.0` - HTML/XML parsing
- `lxml>=4.9.0` - XML processing
- `PyYAML>=6.0` - Configuration management

## Usage

### Single URL Extraction

Extract data from a single university website:

```bash
python -m src.main extract --url https://www.university.edu --type general --output results.json
```

### Batch Processing

Extract from multiple universities:

```bash
# Create a text file with URLs (one per line)
echo "https://university1.edu" > universities.txt
echo "https://university2.edu" >> universities.txt

# Run batch extraction
python -m src.main batch --urls universities.txt --type courses --output-dir ./results/
```

### Available Data Types

| Type | Description | Use Case |
|------|-------------|----------|
| `general` | University name, description, links, contact info | Overview information |
| `courses` | Course listings, codes, credits, prerequisites | Course catalog |
| `faculty` | Faculty names, titles, departments, emails | Faculty directory |
| `admissions` | Requirements, deadlines, test scores, documents | Admissions information |
| `news` | News articles, announcements, dates | Latest updates |

### Command Examples

**Extract general information:**
```bash
python -m src.main extract --url https://www.mit.edu --type general --validate
```

**Extract courses with validation:**
```bash
python -m src.main extract --url https://www.stanford.edu --type courses --output courses.json --validate
```

**Extract faculty information:**
```bash
python -m src.main extract --url https://www.harvard.edu --type faculty --output faculty.json
```

**Extract admissions data:**
```bash
python -m src.main extract --url https://www.yale.edu --type admissions --output admissions.json
```

**List all data types:**
```bash
python -m src.main list-types
```

## Output Format

All extracted data is saved as JSON with metadata:

```json
{
  "status": "success",
  "source_url": "https://university.edu",
  "data_type": "courses",
  "extracted_at": "2026-03-06T10:30:45.123456",
  "validated": true,
  "data": {
    "courses": [
      {
        "code": "CS101",
        "title": "Introduction to Computer Science",
        "credits": "3",
        "description": "Fundamentals of programming..."
      }
    ],
    "total_courses": 1
  }
}
```

## Configuration

Create a `.env` or `config.yaml` file for custom settings:

```yaml
# config.yaml
extraction:
  timeout: 10          # Request timeout in seconds
  retries: 2           # Number of retries on failure
  user_agent: "UniversityExtractor/1.0"

validation:
  enabled: true
  strict: false

output:
  format: "json"
  encoding: "utf-8"
```

## API Reference

### DataExtractor

```python
from src.core.extractor import DataExtractor

extractor = DataExtractor()

# Extract from single URL
result = extractor.extract(
    url="https://university.edu",
    data_type="courses",
    validate=True
)

# Batch extraction
results = extractor.batch_extract(
    urls=["https://uni1.edu", "https://uni2.edu"],
    data_type="faculty",
    output_dir="./results/"
)
```

### Specialized Extractors

```python
from src.extractors.course_extractor import CourseExtractor
from src.extractors.faculty_extractor import FacultyExtractor
from src.extractors.admissions_extractor import AdmissionsExtractor

# Extract courses with filtering
courses = CourseExtractor.extract_with_filter(
    html_content,
    department="Computer Science"
)

# Extract faculty by department
faculty = FacultyExtractor.extract_by_department(
    html_content,
    department="Engineering"
)

# Extract admissions information
admissions = AdmissionsExtractor.extract_admissions(html_content)
```

## Features Detail

### Course Extraction

- Course codes and numbers (e.g., CS101, MATH250)
- Course titles and descriptions
- Credit hours/units
- Prerequisites and corequisites
- Department information

### Faculty Extraction

- Faculty names and titles
- Email addresses and phone numbers
- Department affiliations
- Office locations
- Research interests (when available)

### Admissions Extraction

- Academic requirements
- Application deadlines
- Test score requirements (SAT, ACT, GPA)
- Required documents
- Tuition information
- Contact details

### News Extraction

- Article titles and dates
- Article content
- Author information
- Links to full articles

## Error Handling

The extractor handles various error scenarios:

- **Network errors** - Automatic retry with backoff
- **Invalid URLs** - Format validation before requests
- **Parse failures** - Graceful degradation with error logging
- **Missing data** - Validation warnings for incomplete extractions

## Limitations

- Respects robots.txt and terms of service
- Rate-limited to prevent server overload
- Requires HTML/text content (not JavaScript-rendered content)
- Limited to publicly accessible pages

## Performance

- Single URL extraction: ~2-5 seconds (depends on page size)
- Batch processing: ~10-20 seconds per URL
- Memory efficient: Streams content without loading entire DOM
- No GPU/LLM overhead - pure CPU processing

## Testing

Run the test suite:

```bash
python -m pytest tests/
```

Test coverage includes:
- HTML parsing accuracy
- Data validation
- Error handling
- Batch processing

## Troubleshooting

### Connection Timeout
```bash
# Increase timeout in command
python -m src.main extract --url <url> --type general --output out.json
```

### Empty Results
- Check that the website structure matches expected patterns
- Verify the URL is accessible
- Check logs for parsing errors

### Validation Failures
- Use `--validate` flag to enable validation
- Check output JSON for validation errors
- Ensure required fields are present

## Contributing

To add support for new data types:

1. Create a new extractor in `src/extractors/`
2. Update `parser.py` with new parsing method
3. Update `validator.py` with validation rules
4. Add to `main.py` CLI options

## License

This project is provided as-is for educational and research purposes.

## Version

2.0.0 - University Data Extractor (March 6, 2026)
