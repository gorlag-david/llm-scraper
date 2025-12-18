#!/usr/bin/env python3
"""
llms.txt Scraper - Python Edition
No CORS restrictions, works with any URL!
"""

import requests
import zipfile
import io
import sys
from urllib.parse import urljoin, urlparse
from pathlib import Path
import time

def log(message, is_error=False):
    """Print log message with timestamp"""
    prefix = "❌" if is_error else "✓"
    print(f"{prefix} {message}")

def parse_urls(content, base_url):
    """Parse URLs from llms.txt content"""
    urls = []
    for line in content.split('\n'):
        line = line.strip()

        # Skip empty lines and comments
        if not line or line.startswith('#'):
            continue

        # Handle different URL formats
        if line.startswith('http://') or line.startswith('https://'):
            urls.append(line)
        elif line.startswith('/'):
            # Root-relative path
            parsed = urlparse(base_url)
            urls.append(f"{parsed.scheme}://{parsed.netloc}{line}")
        elif '.' in line or '/' in line:
            # Relative path
            urls.append(urljoin(base_url, line))

    return list(set(urls))  # Remove duplicates

def is_text_file(url, content_type):
    """Check if file is text-based"""
    text_types = ['text/', 'application/json', 'application/xml']
    text_extensions = ['.md', '.txt', '.html', '.css', '.js', '.py', '.java']

    if any(t in content_type for t in text_types):
        return True

    return any(url.endswith(ext) for ext in text_extensions)

def fetch_recursively(initial_urls, base_url, session):
    """Recursively fetch all URLs"""
    files = []
    processed_urls = set()
    url_queue = list(initial_urls)
    processed_count = 0
    error_count = 0

    base_domain = urlparse(base_url).netloc

    log(f"Starting recursive fetch with {len(initial_urls)} initial URLs")

    while url_queue:
        url = url_queue.pop(0)

        # Skip if already processed
        if url in processed_urls:
            continue

        processed_urls.add(url)
        processed_count += 1

        # Only fetch from same domain
        if urlparse(url).netloc != base_domain:
            log(f"Skipping external domain: {url}")
            continue

        print(f"\n[{processed_count}] Fetching: {url}")

        try:
            response = session.get(url, timeout=10)

            if response.status_code != 200:
                error_count += 1
                log(f"HTTP {response.status_code} for {url}", True)
                continue

            content_type = response.headers.get('content-type', '').lower()

            # Only process text files
            if not is_text_file(url, content_type):
                log(f"Skipping non-text file: {url}")
                continue

            content = response.text

            # Create file path
            parsed = urlparse(url)
            path = parsed.path.lstrip('/')
            if not path:
                path = 'index.html'

            # Prevent path traversal
            if '..' in path:
                log(f"Skipping unsafe path: {path}", True)
                continue

            files.append({
                'path': path,
                'content': content,
                'url': url
            })

            log(f"Added: {path} ({len(content)} bytes)")

            # Parse for more URLs (only certain file types)
            if url.endswith(('.txt', '.md', '.html')):
                new_urls = parse_urls(content, url)
                for new_url in new_urls:
                    if new_url not in processed_urls and urlparse(new_url).netloc == base_domain:
                        url_queue.append(new_url)
                        print(f"  → Added to queue: {new_url}")

        except Exception as e:
            error_count += 1
            log(f"Failed to fetch {url}: {str(e)}", True)

        # Small delay to be respectful
        time.sleep(0.1)

    log(f"\nRecursive fetch complete: {len(files)} files, {error_count} errors")
    return files

def main():
    if len(sys.argv) < 2:
        print("Usage: python scraper.py <llms.txt URL> [output.zip]")
        print("\nExample:")
        print("  python scraper.py https://example.com/llms.txt")
        print("  python scraper.py https://example.com/llms.txt my-docs.zip")
        sys.exit(1)

    url = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else f"llms-txt-{int(time.time())}.zip"

    print("=" * 60)
    print("llms.txt Scraper - Python Edition")
    print("=" * 60)
    print(f"\n📥 Target URL: {url}")
    print(f"📦 Output file: {output_file}\n")

    # Create session with retries
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'llms.txt-scraper/1.0'
    })

    try:
        # Step 1: Fetch main llms.txt
        log("Fetching llms.txt...")
        response = session.get(url, timeout=10)

        if response.status_code != 200:
            log(f"Failed to fetch llms.txt: HTTP {response.status_code}", True)
            sys.exit(1)

        main_content = response.text
        log(f"Fetched llms.txt: {len(main_content)} bytes")

        # Step 2: Parse initial URLs
        log("\nParsing URLs...")
        initial_urls = parse_urls(main_content, url)
        log(f"Found {len(initial_urls)} initial URLs")
        for u in initial_urls:
            print(f"  - {u}")

        # Step 3: Recursively fetch all files
        print("\n" + "=" * 60)
        log("Starting recursive fetch...")
        print("=" * 60)
        files = fetch_recursively(initial_urls, url, session)

        # Step 4: Create ZIP
        print("\n" + "=" * 60)
        log("Creating ZIP archive...")

        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Add main llms.txt
            zip_file.writestr('llms.txt', main_content)
            log("Added: llms.txt")

            # Add all fetched files
            for file in files:
                zip_file.writestr(file['path'], file['content'])
                print(f"  Added: {file['path']}")

        # Write to disk
        with open(output_file, 'wb') as f:
            f.write(zip_buffer.getvalue())

        zip_size = len(zip_buffer.getvalue())

        print("\n" + "=" * 60)
        log("✨ SUCCESS!")
        print("=" * 60)
        print(f"\n📊 Statistics:")
        print(f"  • Total files: {len(files) + 1}")
        print(f"  • ZIP size: {zip_size / 1024 / 1024:.2f} MB")
        print(f"  • Output: {output_file}")
        print("\n✓ Download complete!")

    except KeyboardInterrupt:
        print("\n\n⚠ Interrupted by user")
        sys.exit(1)
    except Exception as e:
        log(f"Error: {str(e)}", True)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
