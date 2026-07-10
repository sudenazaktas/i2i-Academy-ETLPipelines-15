"""
Configuration module for the ETL pipeline.
Stores database credentials, target URLs, and scraping parameters.
"""

import os

# ──────────────────────────────────────────────
# Database Configuration (matches docker-compose.yml)
# ──────────────────────────────────────────────
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "etl_books")
DB_USER = os.getenv("POSTGRES_USER", "etl_user")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "etl_pass_2026")

DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# ──────────────────────────────────────────────
# Scraping Configuration
# ──────────────────────────────────────────────
BASE_URL = "https://books.toscrape.com"
CATALOGUE_URL = f"{BASE_URL}/catalogue/page-{{}}.html"
MAX_PAGES = 3  # Number of catalogue pages to scrape

# Polite scraping: seconds to wait between requests
REQUEST_DELAY = 1.0

# HTTP headers to mimic a standard browser
REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

# ──────────────────────────────────────────────
# Rating word-to-number mapping
# ──────────────────────────────────────────────
RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}
