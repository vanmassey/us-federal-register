#!/usr/bin/env python3
"""Snapshot recent documents from the U.S. Federal Register."""

import json
from pathlib import Path
import sys
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


BASE_URL = "https://www.federalregister.gov/api/v1/documents.json"
SOURCE = BASE_URL + "?" + urlencode({"per_page": 50, "order": "newest"})
OUTPUT = Path(__file__).parent / "data" / "latest.json"


def fetch_json(url):
    request = Request(url, headers={"User-Agent": "us-federal-register/1.0"})
    try:
        with urlopen(request, timeout=30) as response:
            data = response.read(10 * 1024 * 1024 + 1)
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(f"could not fetch Federal Register API: {exc}") from exc
    if len(data) > 10 * 1024 * 1024:
        raise ValueError("response exceeds 10 MiB")
    return json.loads(data)


def normalize(payload):
    documents = payload.get("results")
    if not isinstance(documents, list):
        raise ValueError("Federal Register response has no results list")
    normalized = []
    for document in documents:
        normalized.append(
            {
                "document_number": document.get("document_number"),
                "publication_date": document.get("publication_date"),
                "title": document.get("title"),
                "type": document.get("type"),
                "abstract": document.get("abstract"),
                "html_url": document.get("html_url"),
                "agencies": [
                    {"name": agency.get("name"), "slug": agency.get("slug")}
                    for agency in document.get("agencies", [])
                ],
            }
        )
    normalized.sort(
        key=lambda item: (item["publication_date"] or "", item["document_number"] or ""),
        reverse=True,
    )
    return {"source": SOURCE, "documents": normalized}


def main():
    try:
        snapshot = normalize(fetch_json(SOURCE))
        OUTPUT.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"us-federal-register: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote {len(snapshot['documents'])} documents to {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
