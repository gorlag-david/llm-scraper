# llms.txt Scraper - Python Edition

A Python-based scraper for downloading and archiving documentation from llms.txt files. This tool recursively fetches all linked resources and packages them into a convenient ZIP archive.

## Features

- No CORS restrictions (server-side execution)
- Recursive URL parsing and fetching
- Automatic domain boundary enforcement
- Text file filtering (skips binary files)
- Progress tracking with detailed logging
- ZIP archive output
- Path traversal protection

## Requirements

- Python 3.6+
- `requests` library

## Installation

Install the required dependency:

```bash
pip install requests
```

## Usage

Basic usage:

```bash
python scraper.py <llms.txt URL>
```

With custom output filename:

```bash
python scraper.py <llms.txt URL> output.zip
```

### Examples

```bash
# Scrape documentation from example.com
python scraper.py https://example.com/llms.txt

# Save with custom filename
python scraper.py https://example.com/llms.txt my-docs.zip
```

## How It Works

1. Fetches the main `llms.txt` file
2. Parses all URLs from the file (supporting absolute, root-relative, and relative paths)
3. Recursively fetches all text-based resources from the same domain
4. Discovers additional URLs from `.txt`, `.md`, and `.html` files
5. Packages everything into a ZIP archive

## URL Format Support

The scraper supports multiple URL formats in llms.txt:

- Absolute URLs: `https://example.com/docs/page.html`
- Root-relative: `/docs/page.html`
- Relative: `docs/page.html`
- Comments: `# This is a comment`

## Security Features

- Domain boundary enforcement (only fetches from the same domain)
- Path traversal protection (rejects paths containing `..`)
- Text-only file filtering
- Request timeout (10 seconds)
- Respectful crawling (0.1s delay between requests)

## Output

Creates a ZIP file containing:
- The original `llms.txt` file
- All successfully fetched text resources, preserving the URL path structure

## Error Handling

- Graceful handling of network errors
- HTTP status code checking
- Non-text file skipping
- Detailed error logging

## License

MIT
