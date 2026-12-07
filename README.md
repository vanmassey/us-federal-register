# us-federal-register

A tiny Git scraper for recent U.S. Federal Register documents. Each run stores
the 50 newest documents in `data/latest.json`; Git history records changes over
time.

Run locally with `python scrape.py`. Run tests with
`python -m unittest discover -s tests -v`. GitHub Actions refreshes the
snapshot daily and can also be started manually.

Source: [Federal Register API](https://www.federalregister.gov/developers/documentation/api/v1).
