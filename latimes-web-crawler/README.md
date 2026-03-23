# LA Times Web Crawler

A Scrapy-based web crawler that systematically fetches and analyzes pages from [latimes.com](https://www.latimes.com), tracking fetch statistics, file sizes, content types, and discovered URLs.

## Overview

The crawler starts from the LA Times homepage and follows internal links up to a configurable page limit. It produces three output datasets:

- **Fetch log**: Every URL attempted and its HTTP status code
- **Visit log**: Successfully fetched pages with size and outlink counts
- **URL log**: All discovered URLs, labeled as internal (`OK`) or external (`N_OK`)

## Project Structure

```
latimes-web-crawler/
└── LACrawl/
    └── LACrawl/
        ├── spiders/
        │   └── LATimesCrawler.py   # Main Scrapy spider
        ├── items.py                # Scrapy item definitions (Fetch, Visit, URLs)
        ├── pipelines.py            # Output pipeline
        ├── middlewares.py          # Scrapy middlewares
        ├── settings.py             # Scrapy project settings
        ├── createOPFile.py         # Post-processing to generate report
        ├── CrawlReport_latimes.txt # Crawl statistics report
        ├── fetch_latimes.csv       # Fetch log output
        ├── visit_latimes.csv       # Visit log output
        └── urls_latimes.csv        # URL log output
```

## Crawl Statistics (Sample Run)

| Metric | Value |
|--------|-------|
| Pages fetched | 64 |
| Fetch success rate | 100% |
| Total URLs discovered | 17,443 |
| Unique URLs | 2,504 |
| Internal (latimes.com) | 1,559 |
| External | 945 |

**File size distribution:** 62 pages in 100KB–1MB range, 2 pages ≥ 1MB
**Content type:** All pages `text/html`

## Supported File Types

The crawler follows links to: `HTML`, `PDF`, `DOCX`, `JPEG`, `PNG`, `GIF`

Non-HTML media files are followed regardless of domain; HTML links are restricted to `latimes.com`.

## How to Run

```bash
cd LACrawl

# Install dependencies
pip install scrapy

# Run the spider (outputs to CSV files)
scrapy crawl LATimes -o fetch_latimes.csv -t csv

# Generate the crawl report
python LACrawl/createOPFile.py
```

## Configuration

Edit `LATimesCrawler.py` to adjust:

```python
pageLimit = 100   # Maximum pages to crawl (increase for full site crawl)
start_urls = ['https://www.latimes.com']  # Starting point
```
