# Source checker

Checks a list of websites and reports which ones can be crawled.

For each URL it records the HTTP status, the response time, whether robots.txt allows crawling, and a plain verdict such as `ok`, `blocked by site` or `blocked by robots.txt`.

I work in technical support for a social listening platform, where customers often ask whether a list of news sites can be collected. Checking sites one by one is slow, so this does the whole list in one run.

## Run it

Needs Python 3.9 or newer. Nothing to install.

    python source_checker.py urls.txt results.csv

`urls.txt` has one URL per line. Results are printed and saved to the CSV file.

Built with the help of an AI assistant.
