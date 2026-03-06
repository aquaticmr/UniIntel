"""
University data extraction CLI
"""

import argparse
import sys
import json
from .core.extractor import DataExtractor
from .utils.logger import Logger
from .utils.config import Config


def main():
    """Main CLI function for university website extraction"""
    parser = argparse.ArgumentParser(
        description="University Extractor - Extract structured data from university websites (CPU-free, no LLM)"
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Extract command - single URL
    extract_parser = subparsers.add_parser('extract', help='Extract data from a single university website')
    extract_parser.add_argument('--url', required=True, help='University website URL')
    extract_parser.add_argument('--type', default='general', 
                              choices=['general', 'courses', 'faculty', 'admissions', 'news'],
                              help='Type of data to extract')
    extract_parser.add_argument('--output', help='Output JSON file path')
    extract_parser.add_argument('--validate', action='store_true', help='Validate extracted data')
    
    # Batch command - multiple URLs
    batch_parser = subparsers.add_parser('batch', help='Extract data from multiple university websites')
    batch_parser.add_argument('--urls', required=True, help='File with URLs (one per line)')
    batch_parser.add_argument('--type', default='general',
                            choices=['general', 'courses', 'faculty', 'admissions', 'news'],
                            help='Type of data to extract')
    batch_parser.add_argument('--output-dir', required=True, help='Output directory for JSON files')
    
    # List command - show available data types
    subparsers.add_parser('list-types', help='List available data extraction types')
    
    args = parser.parse_args()
    
    logger = Logger.get_instance()
    extractor = DataExtractor()
    
    try:
        if args.command == 'extract':
            logger.info(f"Extracting {args.type} data from {args.url}")
            
            result = extractor.extract(
                args.url,
                args.type,
                validate=args.validate
            )
            
            # Save output if specified
            if args.output and result.get('status') == 'success':
                extractor._save_output(result, args.output)
                print(f"\n✓ Extraction successful")
                print(f"  URL: {args.url}")
                print(f"  Data Type: {args.type}")
                print(f"  Output: {args.output}")
            else:
                print(f"\n✗ Extraction failed: {result.get('error', 'Unknown error')}")
                sys.exit(1)
        
        elif args.command == 'batch':
            # Read URLs from file
            try:
                with open(args.urls, 'r') as f:
                    urls = [line.strip() for line in f if line.strip()]
            except FileNotFoundError:
                logger.error(f"URL file not found: {args.urls}")
                sys.exit(1)
            
            if not urls:
                logger.error("No URLs found in file")
                sys.exit(1)
            
            logger.info(f"Starting batch extraction for {len(urls)} URLs")
            
            results = extractor.batch_extract(
                urls,
                args.type,
                args.output_dir
            )
            
            # Summary
            successful = sum(1 for r in results if r.get('status') == 'success')
            failed = sum(1 for r in results if r.get('status') == 'error')
            
            print(f"\n✓ Batch extraction completed")
            print(f"  Total URLs: {len(urls)}")
            print(f"  Successful: {successful}")
            print(f"  Failed: {failed}")
            print(f"  Output Directory: {args.output_dir}")
            
            if failed > 0:
                print(f"\nFailed URLs:")
                for result in results:
                    if result.get('status') == 'error':
                        print(f"  - {result.get('source_url')}: {result.get('error')}")
        
        elif args.command == 'list-types':
            print("\nAvailable Data Extraction Types:")
            print("  general      - University name, description, links, contact info")
            print("  courses      - Course information (code, title, credits)")
            print("  faculty      - Faculty member information (name, title, email, dept)")
            print("  admissions   - Admissions info (requirements, deadlines, contact)")
            print("  news         - News and announcements")
            print("\nExample usage:")
            print("  python -m src.main extract --url https://example.edu --type courses --output courses.json")
            print("  python -m src.main batch --urls universities.txt --type faculty --output-dir results/")
        
        else:
            parser.print_help()
    
    except KeyboardInterrupt:
        logger.warning("Operation cancelled by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()

