import csv
import sys
from collections import defaultdict

# Increase the CSV field size limit if needed
csv.field_size_limit(sys.maxsize)

# A comprehensive mapping of HTTP status codes to their descriptions.
httpCodeMap = {
    100: "Continue",
    101: "Switching Protocols",
    102: "Processing",
    103: "Early Hints",
    200: "OK",
    201: "Created",
    202: "Accepted",
    203: "Non-Authoritative Information",
    204: "No Content",
    205: "Reset Content",
    206: "Partial Content",
    207: "Multi-Status",
    208: "Already Reported",
    226: "IM Used",
    300: "Multiple Choices",
    301: "Moved Permanently",
    302: "Found",
    303: "See Other",
    304: "Not Modified",
    305: "Use Proxy",
    307: "Temporary Redirect",
    308: "Permanent Redirect",
    400: "Bad Request",
    401: "Unauthorized",
    402: "Payment Required",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    406: "Not Acceptable",
    407: "Proxy Authentication Required",
    408: "Request Timeout",
    409: "Conflict",
    410: "Gone",
    411: "Length Required",
    412: "Precondition Failed",
    413: "Payload Too Large",
    414: "URI Too Long",
    415: "Unsupported Media Type",
    416: "Range Not Satisfiable",
    417: "Expectation Failed",
    418: "I'm a teapot",
    421: "Misdirected Request",
    422: "Unprocessable Entity",
    423: "Locked",
    424: "Failed Dependency",
    425: "Too Early",
    426: "Upgrade Required",
    428: "Precondition Required",
    429: "Too Many Requests",
    431: "Request Header Fields Too Large",
    451: "Unavailable For Legal Reasons",
    500: "Internal Server Error",
    501: "Not Implemented",
    502: "Bad Gateway",
    503: "Service Unavailable",
    504: "Gateway Timeout",
    505: "HTTP Version Not Supported",
    506: "Variant Also Negotiates",
    507: "Insufficient Storage",
    508: "Loop Detected",
    510: "Not Extended",
    511: "Network Authentication Required"
}


def GentxtOPFile(fetchCsv, visitCsv, urlsCsv, txtOPFile, name="Your Name", USCid="Your USC ID", newsSite="latimes.com", noThreads=16):
    # -----------------------
    # 1. Initialize statistics data structures
    # -----------------------
    fetchesAttempted = 0
    fetchesSucceeded = 0
    fetchesFailedOrAborted = 0
    httpStatusCodeCounts = defaultdict(int)

    totalURLsExtracted = 0
    uniqueUrlsExtracted = set()
    uniqueURLsWithinNewsSite = set()
    uniqueURLsOutsideNewsSite = set()

    totalOutlinks = 0
    fileSizeBins = {
        "< 1KB": 0,
        "1KB ~ <10KB": 0,
        "10KB ~ <100KB": 0,
        "100KB ~ <1MB": 0,
        ">=1MB": 0
    }
    contentTypeCount = defaultdict(int)

    # -----------------------
    # 2. Parse the fetch CSV
    # -----------------------
    with open(fetchCsv, newline='', encoding='utf-8') as f:
        fetchReader = csv.DictReader(f, fieldnames=["URL", "Status"])
        next(fetchReader, None)  # Skip header
        for row in fetchReader:
            fetchesAttempted += 1
            status = row["Status"].strip()
            httpStatusCodeCounts[status] += 1

    # Classify status codes: treat 2xx as succeeded; others as failed/aborted.
    for code_str, count in httpStatusCodeCounts.items():
        try:
            code = int(code_str)
        except ValueError:
            fetchesFailedOrAborted += count
            continue
        if 200 <= code < 300:
            fetchesSucceeded += count
        else:
            fetchesFailedOrAborted += count

    # -----------------------
    # 3. Parse the visit CSV
    # -----------------------
    with open(visitCsv, newline='', encoding='utf-8') as f:
        visitReader = csv.DictReader(f, fieldnames=["URL", "Size(Bytes)", "NumOutlinks", "ContentType"])
        next(visitReader, None)  # Skip header
        for row in visitReader:
            totalOutlinks += int(row["NumOutlinks"].strip())
            size = int(row["Size(Bytes)"].strip())
            if size < 1024:
                fileSizeBins["< 1KB"] += 1
            elif size < 10 * 1024:
                fileSizeBins["1KB ~ <10KB"] += 1
            elif size < 100 * 1024:
                fileSizeBins["10KB ~ <100KB"] += 1
            elif size < 1024 * 1024:
                fileSizeBins["100KB ~ <1MB"] += 1
            else:
                fileSizeBins[">=1MB"] += 1

            ctype = row["ContentType"].strip().lower()
            contentTypeCount[ctype] += 1

    # -----------------------
    # 4. Parse the URLs CSV
    # -----------------------
    with open(urlsCsv, newline='', encoding='utf-8') as f:
        urlsReader = csv.DictReader(f, fieldnames=["URL", "IndicatorStatus"])
        next(urlsReader, None)  # Skip header
        for row in urlsReader:
            totalURLsExtracted += 1
            url = row["URL"].strip()
            uniqueUrlsExtracted.add(url)
            if row["IndicatorStatus"].strip() == "OK":
                uniqueURLsWithinNewsSite.add(url)
            else:
                uniqueURLsOutsideNewsSite.add(url)

    # -----------------------
    # 5. Build the final report text
    # -----------------------
    lines = []
    lines.append(f"Name: {name}")
    lines.append(f"USC ID: {USCid}")
    lines.append(f"News site crawled: {newsSite}")
    lines.append(f"Number of threads: {noThreads}\n")
    lines.append("Fetch Statistics")
    lines.append("================")
    lines.append(f"# fetches attempted: {fetchesAttempted}")
    lines.append(f"# fetches succeeded: {fetchesSucceeded}")
    lines.append(f"# fetches failed or aborted: {fetchesFailedOrAborted}\n")
    lines.append("Outgoing URLs:")
    lines.append("==============")
    lines.append(f"Total URLs extracted: {totalURLsExtracted}")
    lines.append(f"# unique URLs extracted: {len(uniqueUrlsExtracted)}")
    lines.append(f"# unique URLs within News Site: {len(uniqueURLsWithinNewsSite)}")
    lines.append(f"# unique URLs outside News Site: {len(uniqueURLsOutsideNewsSite)}\n")
    lines.append("Status Codes:")
    lines.append("=============")
    for code_str, count in sorted(httpStatusCodeCounts.items(), key=lambda x: int(x[0]) if x[0].isdigit() else 9999):
        try:
            code_int = int(code_str)
            description = httpCodeMap.get(code_int, "")
            if description:
                lines.append(f"{code_int} {description}: {count}")
            else:
                lines.append(f"{code_int}: {count}")
        except ValueError:
            lines.append(f"{code_str}: {count}")
    lines.append("")
    lines.append("File Sizes:")
    lines.append("===========")
    for bin_label, bin_count in fileSizeBins.items():
        lines.append(f"{bin_label}: {bin_count}")
    lines.append("")
    lines.append("Content Types:")
    lines.append("==============")
    for ctype, ccount in sorted(contentTypeCount.items()):
        lines.append(f"{ctype}: {ccount}")

    report_text = "\n".join(lines)

    # -----------------------
    # 6. Write report to output file
    # -----------------------
    with open(txtOPFile, "w", encoding="utf-8") as f:
        f.write(report_text)
    
    print(f"Report generated: {txtOPFile}")


if __name__ == "__main__":
    fetch_file = "fetch_latimes.csv"
    visit_file = "visit_latimes.csv"
    urls_file = "urls_latimes.csv"
    output_file = "CrawlReport_latimes.txt"
    
    GentxtOPFile(fetch_file, visit_file, urls_file, output_file, name="Your Name", USCid="Your USC ID", newsSite="latimes.com", noThreads=16)
