import requests
from bs4 import BeautifulSoup
from time import sleep
from random import randint
import json
from urllib.parse import urlparse

# User-Agent to mimic browser behavior and avoid IP blocks
USER_AGENT = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/61.0.3163.100 Safari/537.36'}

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

def scrape_duckduckgo(query):
    """
    Scrape top 10 organic results from DuckDuckGo.
    Ignores ads, boxes, and carousels.
    """
    base_url = "https://www.duckduckgo.com/html/?q="
    search_url = base_url + '+'.join(query.split())  # Replace spaces with '+'
    response = requests.get(search_url, headers=USER_AGENT)
    soup = BeautifulSoup(response.text, "html.parser")
    results = []

    # Extract organic search results
    for link in soup.find_all("a", attrs={"class": "result__a"}):
        url = normalize_url(link.get('href'))  # Normalize URLs
        if url not in results:  # Avoid duplicates
            results.append(url)
        if len(results) == 10:  # Limit to top 10 results
            break

    return results

def main():
    """
    Main function to orchestrate the scraping process.
    Handles delays, batch querying, and saving results.
    """
    try:
        # Read queries from the input file
        with open('data/100QueriesSet4.txt', 'r') as file:
            queries = file.readlines()

        results_dict = {}  # Dictionary to store results

        for i, query in enumerate(queries):
            query = query.strip()  # Remove extra spaces/newlines
            print(f"Scraping query {i + 1}: {query}")
            results = scrape_duckduckgo(query)

            # Handle fewer than 10 results
            if len(results) < 10:
                print(f"Only {len(results)} results found for query: {query}")

            results_dict[query] = results  # Save results

            # Random delay between 10-100 seconds
            sleep_time = randint(10, 100)
            print(f"Sleeping for {sleep_time} seconds...")
            sleep(sleep_time)

        # Save results as JSON
        with open('output/results.json', 'w') as outfile:
            json.dump(results_dict, outfile, indent=4)
        print("Scraping complete. Results saved to output/results.json.")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
