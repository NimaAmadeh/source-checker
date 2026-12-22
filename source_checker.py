"""Check a list of URLs: HTTP status, response time, and whether robots.txt allows crawling.

Usage: python source_checker.py urls.txt results.csv
"""
import csv
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

USER_AGENT = "source-checker/1.0"
TIMEOUT = 10


def fetch(url):
    """Return (status code or None, body text, error message)."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            return response.status, response.read(500_000).decode("utf-8", "replace"), ""
    except urllib.error.HTTPError as error:
        return error.code, "", ""
    except Exception as error:
        return None, "", str(error)


def robots_allows(url):
    """Return 'yes', 'no', or 'unknown' when robots.txt cannot be read."""
    parts = urlsplit(url)
    status, body, _ = fetch(f"{parts.scheme}://{parts.netloc}/robots.txt")
    if status == 404:
        return "yes"  # no robots.txt means no restrictions
    if status != 200:
        return "unknown"
    parser = RobotFileParser()
    parser.parse(body.splitlines())
    return "yes" if parser.can_fetch(USER_AGENT, url) else "no"


def verdict(status, robots):
    if status is None:
        return "no response"
    if status in (401, 402, 403, 429):
        return "blocked by site"
    if status >= 400:
        return "page error"
    if robots == "no":
        return "blocked by robots.txt"
    return "ok" if robots == "yes" else "check robots.txt by hand"


def check(url):
    if "://" not in url:
        url = "https://" + url
    start = time.time()
    status, _, error = fetch(url)
    seconds = round(time.time() - start, 2)
    robots = robots_allows(url) if status is not None else "unknown"
    return {"url": url, "status": status or "", "seconds": seconds,
            "robots_allows": robots, "verdict": verdict(status, robots), "error": error}


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as file:
        urls = [line.strip() for line in file if line.strip()]
    if not urls:
        sys.exit("No URLs found in the input file.")
    with ThreadPoolExecutor(max_workers=10) as pool:
        rows = list(pool.map(check, urls))
    with open(sys.argv[2], "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(f"{row['verdict']:<26}{row['status']!s:<6}{row['url']}")


if __name__ == "__main__":
    main()
