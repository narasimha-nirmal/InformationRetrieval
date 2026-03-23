# Search Engine Comparison: DuckDuckGo vs Google

Compares search result quality and ranking between DuckDuckGo and Google across 100 queries using overlap analysis and Spearman rank correlation.

## Overview

Two search engines are evaluated side-by-side:
- **Scraper** (`scripts/scraper.py`): Fetches top-10 DuckDuckGo results for each query
- **Comparator** (`scripts/compare_res.py`): Measures overlap and ranking similarity against Google reference results

## Project Structure

```
search-engine-comparison/
├── data/
│   ├── 100QueriesSet4.txt      # 100 search queries used for evaluation
│   └── Google_Result4.json     # Google reference results (ground truth)
├── scripts/
│   ├── scraper.py              # DuckDuckGo scraper
│   └── compare_res.py          # Overlap & Spearman correlation analysis
└── output/
    ├── results.json            # DuckDuckGo scraped results
    ├── results.csv             # Per-query comparison statistics
    └── results.txt             # Summary report
```

## Metrics

| Metric | Description |
|--------|-------------|
| Overlap count | Number of URLs appearing in both engines' top-10 |
| Percent overlap | Overlap as a fraction of 10 results |
| Spearman coefficient | Rank correlation for overlapping results |

## Key Findings

- Average overlapping results per query: **1.58** (~15.8% overlap)
- Average Spearman coefficient: **-5.96**
- Conclusion: Google and DuckDuckGo return substantially different results with little shared ranking agreement

## How to Run

```bash
# Step 1: Scrape DuckDuckGo results
cd scripts
python scraper.py

# Step 2: Compare against Google reference data
python compare_res.py
```

## Dependencies

```bash
pip install requests beautifulsoup4 pandas
```

## Notes

- `scraper.py` introduces random delays (10–100 seconds) between requests to avoid rate limiting.
- URL normalization strips `www.` prefixes and trailing slashes for fair comparison.
- Run from the project root so relative paths (`data/`, `output/`) resolve correctly.
