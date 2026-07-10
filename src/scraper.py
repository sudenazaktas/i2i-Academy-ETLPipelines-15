"""
Scraper module – Extraction layer of the ETL pipeline.

Scrapes book data from books.toscrape.com:
  • Title
  • Price (raw string, e.g. "£51.77")
  • Rating (word, e.g. "Three")
  • Availability (text, e.g. "In stock")

Respects rate-limiting via configurable delay between requests.
"""

import time
from typing import List, Dict

import requests
from bs4 import BeautifulSoup

from src.config import (
    BASE_URL,
    CATALOGUE_URL,
    MAX_PAGES,
    REQUEST_DELAY,
    REQUEST_HEADERS,
)


def scrape_single_page(page_number: int) -> List[Dict[str, str]]:
    """Scrape all book entries from a single catalogue page."""
    url = CATALOGUE_URL.format(page_number)
    response = requests.get(url, headers=REQUEST_HEADERS, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    books: List[Dict[str, str]] = []

    for article in soup.select("article.product_pod"):
        # ── Title ──
        title_tag = article.select_one("h3 > a")
        title = title_tag["title"] if title_tag else "Unknown"

        # ── Price ──
        price_tag = article.select_one("p.price_color")
        price_raw = price_tag.get_text(strip=True) if price_tag else "0"

        # ── Rating (stored as CSS class, e.g. "star-rating Three") ──
        rating_tag = article.select_one("p.star-rating")
        rating_word = "Zero"
        if rating_tag:
            classes = rating_tag.get("class", [])
            for cls in classes:
                if cls != "star-rating":
                    rating_word = cls
                    break

        # ── Availability ──
        avail_tag = article.select_one("p.instock.availability")
        availability = avail_tag.get_text(strip=True) if avail_tag else "Unknown"

        books.append(
            {
                "title": title,
                "price_raw": price_raw,
                "rating_word": rating_word,
                "availability": availability,
            }
        )

    return books


def extract_books() -> List[Dict[str, str]]:
    """
    Main extraction entry-point.
    Iterates through catalogue pages and collects raw book data.
    Returns a list of dictionaries with raw (uncleaned) fields.
    """
    all_books: List[Dict[str, str]] = []

    for page in range(1, MAX_PAGES + 1):
        print(f"  [EXTRACT] Scraping page {page}/{MAX_PAGES} ...")
        page_books = scrape_single_page(page)
        all_books.extend(page_books)

        if page < MAX_PAGES:
            time.sleep(REQUEST_DELAY)  # polite delay

    print(f"  [EXTRACT] Total raw records scraped: {len(all_books)}")
    return all_books
