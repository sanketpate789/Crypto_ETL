import psycopg2
from psycopg2.extras import execute_values
import pandas as pd
from logger import get_logger
from config import DB_CONFIG

logger = get_logger()

def get_connection():
    try:
        conn = psycopg2.connect(**DB_CONFIG, connect_timeout=5)
        logger.info("Database Connection established")
        return conn
    except Exception as e:
        logger.error(f"Failed to connect to Database: {e}")
        raise

def create_table(conn):
    try:
        with conn.cursor() as cursor:
            # ONLY the price table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS crypto_prices(
                    datetime      TIMESTAMP,
                    open          NUMERIC,
                    high          NUMERIC,
                    low           NUMERIC,
                    close         NUMERIC,
                    symbol        VARCHAR(20),
                    ingested_at   TIMESTAMP,
                    CONSTRAINT unique_candle UNIQUE (datetime, symbol)
                );
            """)
            conn.commit()
            logger.info("Price table is ready.")
    except Exception as e:
        logger.error(f"Table creation error: {e}")
        conn.rollback()

def load_chunk(chunk, conn):
    if chunk.empty:
        return
    try:
        data_tuples = [
            (row.datetime, row.open, row.high, row.low, row.close, row.symbol, row.ingested_at)
            for row in chunk.itertuples(index=False)
        ]
        sql = """
            INSERT INTO crypto_prices 
            (datetime, open, high, low, close, symbol, ingested_at)
            VALUES %s
            ON CONFLICT (datetime, symbol) DO UPDATE SET
                open = EXCLUDED.open, high = EXCLUDED.high,
                low = EXCLUDED.low, close = EXCLUDED.close,
                ingested_at = EXCLUDED.ingested_at;
        """
        with conn.cursor() as cursor:
            execute_values(cursor, sql, data_tuples)
            conn.commit()
            logger.info(f"Loaded {len(chunk)} rows.")
    except Exception as e:
        logger.error(f"Load error: {e}")
        conn.rollback()
        raise e