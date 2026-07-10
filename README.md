# i2i Academy – ETL Pipeline (Web Scraping → PostgreSQL)

A standalone Python ETL (Extract, Transform, Load) pipeline that scrapes book data from [books.toscrape.com](https://books.toscrape.com), cleans and transforms it using Pandas, and loads it into a PostgreSQL database running inside a Docker container.

## Features

- **Web Scraping** – Extracts book title, price, rating, and availability from a public catalogue using `requests` and `BeautifulSoup`.
- **Data Transformation** – Cleans currency symbols, converts types, handles missing values, and adds execution timestamps via `pandas`.
- **Dockerised Database** – Runs PostgreSQL 16 in a Docker container for isolated, reproducible storage.
- **Idempotent Loading** – Uses `INSERT … ON CONFLICT DO UPDATE` (upsert) so the script can be run multiple times without creating duplicates.
- **Execution Logging** – Prints a clear summary showing rows scraped, transformed, and loaded.

## Tech Stack

| Layer       | Technology                      |
|-------------|---------------------------------|
| Extraction  | Python, Requests, BeautifulSoup |
| Transform   | Pandas                          |
| Load        | SQLAlchemy, psycopg2            |
| Database    | PostgreSQL 16 (Docker)          |

## Prerequisites

- **Python 3.10+**
- **Docker** & **Docker Compose**

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/i2i-Academy-ConnectingACloudService-1.git
cd i2i-Academy-ConnectingACloudService-1

# 2. Start PostgreSQL container
docker compose up -d

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Run the ETL pipeline
python -m src.main
```

## Project Structure

```
.
├── docker-compose.yml      # PostgreSQL container definition
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
└── src/
    ├── __init__.py
    ├── config.py            # Centralised configuration
    ├── scraper.py           # Extraction layer (web scraping)
    ├── transformer.py       # Transformation layer (data cleaning)
    ├── loader.py            # Loading layer (database upsert)
    └── main.py              # Pipeline orchestrator
```

## Idempotency

Running `python -m src.main` multiple times will **update existing records** (matched by book title) rather than inserting duplicates, thanks to PostgreSQL's `ON CONFLICT DO UPDATE` clause.

## License

This project was created as part of the i2i Academy training programme.
