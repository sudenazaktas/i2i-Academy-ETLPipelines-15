"""
main.py -- ETL Pipeline Orchestrator

Coordinates the full Extract -> Transform -> Load workflow and
prints a summary report upon completion.
"""

import sys
import os
import time
from datetime import datetime, timezone

# Fix encoding for Windows terminals with non-UTF-8 locales
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
    sys.stdout.reconfigure(encoding="utf-8")

from src.scraper import extract_books
from src.transformer import transform_books
from src.loader import load_books


BANNER = """
+==============================================================+
|        i2i Academy - ETL Pipeline (books.toscrape.com)        |
+==============================================================+
"""


def main():
    print(BANNER)
    pipeline_start = time.time()
    utc_now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"  Pipeline started at {utc_now}\n")

    # ------------- EXTRACT -------------
    print("-" * 50)
    print("  STEP 1 / 3 -- EXTRACTION (Web Scraping)")
    print("-" * 50)
    try:
        raw_books = extract_books()
    except Exception as exc:
        print(f"  [ERROR] Extraction failed: {exc}")
        sys.exit(1)
    scraped_count = len(raw_books)

    # ------------- TRANSFORM -------------
    print()
    print("-" * 50)
    print("  STEP 2 / 3 -- TRANSFORMATION (Data Cleaning)")
    print("-" * 50)
    try:
        clean_df = transform_books(raw_books)
    except Exception as exc:
        print(f"  [ERROR] Transformation failed: {exc}")
        sys.exit(1)
    transformed_count = len(clean_df)

    # ------------- LOAD -------------
    print()
    print("-" * 50)
    print("  STEP 3 / 3 -- LOADING (PostgreSQL via Docker)")
    print("-" * 50)
    try:
        processed, total_in_db = load_books(clean_df)
    except Exception as exc:
        print(f"  [ERROR] Loading failed: {exc}")
        print("  Hint: Make sure the PostgreSQL Docker container is running:")
        print("        docker compose up -d")
        sys.exit(1)

    # ------------- SUMMARY -------------
    elapsed = round(time.time() - pipeline_start, 2)
    print()
    print("=" * 50)
    print("  ETL PIPELINE -- EXECUTION SUMMARY")
    print("=" * 50)
    print(f"  [OK] Rows Scraped       : {scraped_count}")
    print(f"  [OK] Rows Transformed   : {transformed_count}")
    print(f"  [OK] Rows Loaded to DB  : {processed}")
    print(f"  [OK] Total Rows in DB   : {total_in_db}")
    print(f"  [OK] Elapsed Time       : {elapsed}s")
    print("=" * 50)
    print("  Pipeline completed successfully!")
    print()


if __name__ == "__main__":
    main()
