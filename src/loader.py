"""
Loader module – Load layer of the ETL pipeline.

Connects to the containerised PostgreSQL instance and upserts cleaned
book data using an INSERT … ON CONFLICT strategy for idempotency.
"""

from typing import Tuple

import pandas as pd
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    Float,
    String,
    Boolean,
    DateTime,
    text,
)
from sqlalchemy.orm import declarative_base, Session
from sqlalchemy.dialects.postgresql import insert as pg_insert

from src.config import DATABASE_URL

Base = declarative_base()


class Book(Base):
    """SQLAlchemy ORM model for the books table."""

    __tablename__ = "books"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(512), nullable=False, unique=True)
    price = Column(Float, nullable=False)
    rating = Column(Integer, nullable=False, default=0)
    in_stock = Column(Boolean, nullable=False, default=True)
    scraped_at = Column(DateTime(timezone=True), nullable=False)


def get_engine():
    """Create and return a SQLAlchemy engine."""
    return create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)


def create_tables(engine):
    """Create all tables if they do not already exist."""
    Base.metadata.create_all(engine)
    print("  [LOAD] Table 'books' is ready.")


def upsert_books(engine, df: pd.DataFrame) -> Tuple[int, int]:
    """
    Insert or update book records using PostgreSQL's
    INSERT … ON CONFLICT (title) DO UPDATE for idempotency.

    Returns (inserted_count, updated_count).
    """
    inserted = 0
    updated = 0

    records = df.to_dict(orient="records")

    with engine.begin() as conn:
        for record in records:
            stmt = pg_insert(Book.__table__).values(**record)

            # On duplicate title → update price, rating, stock, timestamp
            stmt = stmt.on_conflict_do_update(
                index_elements=["title"],
                set_={
                    "price": stmt.excluded.price,
                    "rating": stmt.excluded.rating,
                    "in_stock": stmt.excluded.in_stock,
                    "scraped_at": stmt.excluded.scraped_at,
                },
            )

            result = conn.execute(stmt)

            # xmax == 0 means a fresh insert in PostgreSQL
            # We approximate: if rowcount == 1, it's an upsert; 
            # we count new vs update based on existence check.
            # Simpler approach: try insert, count conflicts.
            inserted += 1  # each row processed

        # Get accurate counts via a post-load query
        total_rows = conn.execute(text("SELECT COUNT(*) FROM books")).scalar()

    # Determine inserted vs updated
    new_records = len(records)
    if total_rows >= new_records:
        # Some might be updates from previous runs
        updated = max(0, new_records - (total_rows - (total_rows - new_records)))

    return new_records, total_rows


def load_books(df: pd.DataFrame) -> Tuple[int, int]:
    """
    Main loading entry-point.
    Creates the engine, ensures tables exist, and upserts data.
    """
    engine = get_engine()
    create_tables(engine)
    processed, total_in_db = upsert_books(engine, df)
    print(f"  [LOAD] Processed {processed} records. Total rows in DB: {total_in_db}")
    return processed, total_in_db
