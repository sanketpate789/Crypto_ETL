# Crypto Market ETL Pipeline

A production-grade ETL pipeline that extracts historical OHLCV data for top cryptocurrencies from the TwelveData API, transforms it using memory-efficient chunked processing, and loads it into a PostgreSQL database. Includes structured logging and email alerts on failure.

---

## Architecture

```
TwelveData API
      │
      ▼
 Extract (stream)
 ├── Streams raw JSON to disk (iter_content)
 └── Converts to JSONL using ijson (memory-efficient)
      │
      ▼
 Transform (chunked)
 ├── Reads JSONL in 1000-row pandas chunks
 ├── Fixes dtypes (datetime, float)
 ├── Adds metadata (symbol, ingested_at)
 └── Saves processed CSV (optional, debug flag)
      │
      ▼
 Load (upsert)
 ├── psycopg2 connection via DB_CONFIG
 ├── CREATE TABLE IF NOT EXISTS
 └── INSERT with ON CONFLICT (datetime, symbol) DO UPDATE
      │
      ▼
 PostgreSQL (crypto_prices table)
```

---

## Project Structure

```
Crypto_ETL/
├── Extract/
│   ├── __init__.py
│   └── Fetch_data.py         # Stream API → raw JSON → JSONL
├── Transform/
│   ├── __init__.py
│   └── transform_data.py     # Chunked pandas cleaning
├── Load/
│   ├── __init__.py
│   └── Load.py               # psycopg2 upsert to PostgreSQL
├── utils/
│   ├── __init__.py
│   └── email_alert.py        # SMTP failure notification
├── Data/
│   ├── Raw/                  # Streamed JSON + JSONL files
│   └── Processed/            # Cleaned CSVs (debug mode)
├── logs/
│   └── pipeline.log          # Full pipeline run history
├── config.py                 # Business settings + env loader
├── logger.py                 # Dual handler logging setup
├── Pipeline.py               # Main orchestrator
├── .env                      # Secrets (not committed)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Key Technical Decisions

### Memory-efficient ingestion
Instead of loading the full API response into RAM with `response.json()`, the pipeline streams raw bytes to disk using `stream=True` and `iter_content(chunk_size=8192)`. The raw JSON is then parsed incrementally with `ijson` — avoiding loading the full file into memory at any point.

### Chunked transformation
Pandas reads the JSONL file in chunks of 1000 rows using `chunksize=1000`. Each chunk is transformed and yielded to the load module via a Python generator — memory usage stays flat regardless of dataset size.

### Upsert with ON CONFLICT
Each INSERT uses `ON CONFLICT (datetime, symbol) DO UPDATE` — so running the pipeline multiple times never creates duplicates. Only new candles get inserted; existing rows get updated if values change.

### Structured logging
Python's `logging` module is configured with two handlers:
- `StreamHandler` (INFO+) — clean console output during runs
- `FileHandler` (DEBUG+) — full detail written to `logs/pipeline.log`

### Email alerts
On pipeline failure, `smtplib` sends a CRITICAL alert email via Gmail SMTP with the error message and a reference to the log file.

---

## Setup

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/crypto-etl-pipeline.git
cd crypto-etl-pipeline
```

### 2. Create and activate virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create `.env` file
```
TWELVEDATA_API_KEY=your_api_key

DB_HOST=localhost
DB_PORT=5432
DB_NAME=crypto_etl
DB_USER=postgres
DB_PASSWORD=your_password

SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
MAIL_USERNAME=your@gmail.com
MAIL_PASSWORD=your_app_password
MAIL_FROM_ADDRESS=your@gmail.com
MAIL_TO_ADDRESS=your@gmail.com
```

> For Gmail, generate an App Password at myaccount.google.com → Security → 2-Step Verification → App Passwords

### 5. Create the database
```sql
CREATE DATABASE crypto_etl;
```

### 6. Run the pipeline
```bash
python -m Pipeline
```

---

## Database Schema

```sql
CREATE TABLE crypto_prices (
    datetime      TIMESTAMP,
    open          NUMERIC,
    high          NUMERIC,
    low           NUMERIC,
    close         NUMERIC,
    symbol        VARCHAR(20),
    ingested_at   TIMESTAMP,
    CONSTRAINT unique_candle UNIQUE (datetime, symbol)
);
```

---

## Configuration

Edit `config.py` to change pipeline behaviour:

| Variable | Default | Description |
|---|---|---|
| `COINS` | `["BTC/USD", "ETH/USD", "USDT/USD", "XRP/USD"]` | Coins to fetch |
| `OUTPUT_SIZE` | `5000` | Max candles per coin |
| `TIME_INTERVAL` | `"1day"` | Candle interval |
| `BASE_URL` | `https://api.twelvedata.com/time_series` | TwelveData endpoint |
| `SAVE_PROCESSED` | `True` | Save cleaned CSV to Data/Processed/ |

---

## Sample Output

```
2026-03-25 10:29:14 - INFO - Pipeline started
2026-03-25 10:29:14 - INFO - Database Connection established
2026-03-25 10:29:14 - INFO - Data fetching from BTC/USD
2026-03-25 10:29:17 - INFO - Converted 4208 records to JSONL for BTC/USD
2026-03-25 10:29:17 - INFO - Starting transform for BTC/USD
2026-03-25 10:29:18 - INFO - Loaded 1000 rows into crypto_prices
2026-03-25 10:29:18 - INFO - Loaded 1000 rows into crypto_prices
2026-03-25 10:29:18 - INFO - Loaded 1000 rows into crypto_prices
2026-03-25 10:29:18 - INFO - Loaded 1000 rows into crypto_prices
2026-03-25 10:29:19 - INFO - Loaded 208 rows into crypto_prices
2026-03-25 10:29:19 - INFO - Transform complete for BTC/USD
...
2026-03-25 10:29:29 - INFO - Pipeline completed successfully
```

---

## Data Loaded

| Symbol | Rows | History From |
|---|---|---|
| BTC/USD | 4,208 | September 2014 |
| ETH/USD | 1,655 | September 2021 |
| USDT/USD | 3,267 | April 2017 |
| XRP/USD | 2,990 | January 2018 |

**Total: 12,120 rows across 4 coins**

---

## Requirements

```
requests
pandas
psycopg2-binary
python-dotenv
ijson
```

---

## What I Learned

- Streaming large API responses with `stream=True` and `iter_content`
- Memory-efficient JSON parsing with `ijson`
- Python generator functions for chunked data processing
- Production logging with dual handlers (console + file)
- PostgreSQL upsert patterns with `ON CONFLICT`
- SMTP email alerts using `smtplib` and `MIMEMultipart`
- Separation of concerns across extract, transform, load modules

---

## Next Steps

- Deploy on AWS EC2 with daily cron scheduling
- Move raw/processed files to AWS S3
- Replace local PostgreSQL with AWS RDS
- Add CloudWatch monitoring
- Extend to real-time streaming with Apache Kafka
