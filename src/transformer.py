"""
Transformer module – Transform layer of the ETL pipeline.

Takes raw scraped data and produces a clean Pandas DataFrame:
  1. Converts price strings ("£51.77") → float (51.77)
  2. Maps rating words ("Three") → integers (3)
  3. Normalises availability to boolean (True / False)
  4. Drops rows with missing critical fields
  5. Stamps each row with an execution timestamp
"""

from datetime import datetime, timezone
from typing import List, Dict

import pandas as pd

from src.config import RATING_MAP


def transform_books(raw_books: List[Dict[str, str]]) -> pd.DataFrame:
    """
    Clean and transform raw scraped records into a structured DataFrame.
    """
    df = pd.DataFrame(raw_books)
    initial_count = len(df)

    # -- 1. Price: strip all non-numeric characters except dots, then convert --
    df["price"] = df["price_raw"].str.replace(r"[^0-9.]", "", regex=True)
    df["price"] = pd.to_numeric(df["price"], errors="coerce")

    # ── 2. Rating: map word → integer ──
    df["rating"] = df["rating_word"].map(RATING_MAP)
    df["rating"] = df["rating"].fillna(0).astype(int)

    # ── 3. Availability: normalise to boolean ──
    df["in_stock"] = df["availability"].str.lower().str.contains("in stock", na=False)

    # ── 4. Drop rows where price could not be parsed ──
    before_drop = len(df)
    df = df.dropna(subset=["price"])
    dropped = before_drop - len(df)
    if dropped:
        print(f"  [TRANSFORM] Dropped {dropped} rows with unparseable price.")

    # ── 5. Execution timestamp (UTC) ──
    df["scraped_at"] = datetime.now(timezone.utc)

    # ── 6. Keep only clean columns ──
    df = df[["title", "price", "rating", "in_stock", "scraped_at"]].copy()
    df = df.reset_index(drop=True)

    print(f"  [TRANSFORM] Rows in: {initial_count}  →  Rows out: {len(df)}")
    return df
