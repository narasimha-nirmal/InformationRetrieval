import json
import pandas as pd
from urllib.parse import urlparse

def normalize_url(url):
    """
    Normalize URLs to enable proper matching:
    - Remove http/https protocol.
    - Treat www.xyz.com and xyz.com as equivalent.
    - Remove trailing slashes.
    """
    try:
        parsed_url = urlparse(url)
        netloc = parsed_url.netloc.replace("www.", "")  # Remove 'www.'
        path = parsed_url.path.rstrip("/")  # Remove trailing slash
        return f"{netloc}{path}"  # Combine normalized netloc and path
    except Exception as e:
        print(f"Error normalizing URL: {url}, Error: {e}")
        return url  # Return the original URL if normalization fails

def calculate_spearman(google_ranks, scraped_ranks):
    """
    Calculate Spearman correlation using the formula:
    r_s = 1 - (6 * Σd_i^2) / (n * (n^2 - 1))
    """
    n = len(google_ranks)
    
    if n == 1:
        # Special case for a single overlap
        return 1.0 if google_ranks[0] == scraped_ranks[0] else 0.0

    # Calculate d_i^2
    differences = [(google_ranks[i] - scraped_ranks[i]) for i in range(n)]
    di_squared_sum = sum(d ** 2 for d in differences)

    # Apply Spearman formula
    spearman = 1 - (6 * di_squared_sum) / (n * (n ** 2 - 1))
    return spearman

def calculate_overlap_and_spearman(google_data, scraped_data):
    """
    Compute overlap, percent overlap, and Spearman correlation between Google and scraped results.
    """
    results = []
    for i, (query, google_results) in enumerate(google_data.items(), start=1):
        scraped_results = scraped_data.get(query, [])

        # Normalize both lists
        normalized_google_results = [normalize_url(url) for url in google_results]
        normalized_scraped_results = [normalize_url(url) for url in scraped_results]

        # Calculate overlap
        overlap_urls = set(normalized_google_results) & set(normalized_scraped_results)
        overlap_count = len(overlap_urls)
        percent_overlap = (overlap_count / len(normalized_google_results)) * 100 if google_results else 0

        # Rank lists for Spearman calculation
        google_ranks = []
        scraped_ranks = []
        for url in overlap_urls:
            google_ranks.append(normalized_google_results.index(url) + 1)
            scraped_ranks.append(normalized_scraped_results.index(url) + 1)

        # Calculate Spearman Coefficient
        spearman_coeff = calculate_spearman(google_ranks, scraped_ranks) if overlap_count > 0 else 0.0

        # Append results for the current query using "Query X" format
        results.append([f"Query {i}", overlap_count, percent_overlap, spearman_coeff])

    return results

def main():
    """
    Main function to compute overlap and correlation, and save results in CSV.
    """
    try:
        print("Script started...")
        # Load Google reference dataset
        with open('data/Google_Result4.json', 'r') as google_file:
            google_data = json.load(google_file)

        # Load scraped dataset
        with open('output/results.json', 'r') as scraped_file:
            scraped_data = json.load(scraped_file)

        # Calculate overlap and Spearman correlation
        stats = calculate_overlap_and_spearman(google_data, scraped_data)

        # Convert to DataFrame for saving as CSV
        df = pd.DataFrame(stats, columns=[
            "Queries",
            "Number of Overlapping Results",
            "Percent Overlap",
            "Spearman Coefficient",
        ])
        # Add averages row
        averages = {
            "Queries": "Averages",
            "Number of Overlapping Results": df["Number of Overlapping Results"].mean(),
            "Percent Overlap": df["Percent Overlap"].mean(),
            "Spearman Coefficient": df["Spearman Coefficient"].mean(),
        }
        df = pd.concat([df, pd.DataFrame([averages])], ignore_index=True)

        # Save results to CSV
        df.to_csv('output/results.csv', index=False)
        print("Comparison complete. Results saved to output/results.csv.")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
