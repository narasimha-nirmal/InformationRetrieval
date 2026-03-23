# Information Retrieval Projects

A collection of four projects covering core information retrieval topics: search engine evaluation, web crawling, inverted indexing, and document reading via MCP.

## Projects

### 1. [Search Engine Comparison](./search-engine-comparison/)

Compares top-10 search results from DuckDuckGo against Google across 100 queries. Evaluates result overlap and ranking similarity using Spearman rank correlation.

**Stack:** Python, BeautifulSoup, Pandas
**Key result:** ~15.8% average overlap; Spearman coefficient of -5.96 indicating divergent ranking strategies

---

### 2. [LA Times Web Crawler](./latimes-web-crawler/)

A Scrapy spider that crawls [latimes.com](https://www.latimes.com), logging fetch statistics, file sizes, content types, and all discovered internal/external URLs.

**Stack:** Python, Scrapy
**Key result:** 64 pages fetched, 2,504 unique URLs discovered (1,559 internal, 945 external)

---

### 3. [Inverted Index with MapReduce](./inverted-index-mapreduce/)

Builds unigram and bigram inverted indices over a 70-document legal corpus using Hadoop MapReduce. Each index entry maps a term to a posting list of `docID:frequency` pairs.

**Stack:** Java, Hadoop MapReduce
**Key result:** Full unigram index + targeted bigram index for 5 selected phrases

---

### 4. [PDF & Text Reader MCP Server](./pdf-text-reader-mcp/)

An MCP server built with FastMCP that exposes a `read_from_pdf_or_txt_file` tool, enabling MCP clients (e.g. Claude Desktop) to read PDF and plain-text documents.

**Stack:** Python, FastMCP, PyPDF2

---

## Repository Structure

```
InformationRetrieval/
├── search-engine-comparison/     # DuckDuckGo vs Google evaluation
├── latimes-web-crawler/          # Scrapy web crawler for latimes.com
├── inverted-index-mapreduce/     # Hadoop MapReduce indexing
└── pdf-text-reader-mcp/          # FastMCP document reader server
```

## Quick Start

Each project has its own README with setup and usage instructions. Navigate to the project folder of interest to get started.
