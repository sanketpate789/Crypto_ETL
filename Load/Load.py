import psycopg2
import pandas as pd
from logger import get_logger
from config import DB_CONFIG

logger = get_logger()

def get_connection():
    
    conn= psycopg2.connect(**DB_CONFIG)
    
    logger.info("Database Connection established")
    
    return conn

def create_table(conn):
    try:
        cursor=conn.cursor()
        sql ="""CREATE TABLE IF NOT EXISTS crypto_prices(
        datetime      TIMESTAMP,
        open          NUMERIC,
        high          NUMERIC,
        low           NUMERIC,
        close         NUMERIC,
        symbol        VARCHAR(20),
        ingested_at   TIMESTAMP,
        
       CONSTRAINT unique_candle UNIQUE (datetime, symbol) )
        """
        cursor.execute(sql)
        conn.commit()  
        cursor.close()  
        
    except Exception as e:
        logger.error(f"Connection error {e}")    
        
def load_chunk(chunk,conn):
    try:
        cursor=conn.cursor()
        sql= ("""
                       insert into crypto_prices
                        (datetime, open, high, low, close, symbol, ingested_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (datetime, symbol) DO UPDATE
                            SET datetime = EXCLUDED.datetime,
                                open = EXCLUDED.open,
                                high = EXCLUDED.high,
                                low = EXCLUDED.low,
                                close = EXCLUDED.close,
                                ingested_at = EXCLUDED.ingested_at
                       """)
        
        for row in chunk.itertuples(index=False):
            cursor.execute(sql,(row.datetime,row.open, row.high, row.low, row.close, row.symbol, row.ingested_at))
            
        conn.commit()
        cursor.close()
        logger.info(f"Loaded {len(chunk)} rows into crypto_prices")
            
            
    except Exception as e:
        logger.error(f"an error occored {e}") 
        conn.rollback()       
    
    
if __name__ == "__main__":
    
    conn = get_connection()
    # create table
    create_table(conn)
        
        # read one chunk from your existing JSONL to test load
    chunks = pd.read_json("Data/Raw/BTC_USD_raw.jsonl", lines=True, chunksize=1000)
    first_chunk = next(iter(chunks))
        
        # fix dtypes same as transform does
    first_chunk["datetime"] = pd.to_datetime(first_chunk["datetime"])
    first_chunk["symbol"] = "BTC/USD"
    first_chunk["ingested_at"] = pd.Timestamp.now()
        
        # test load
    load_chunk(first_chunk, conn)
        
        # close connection
    conn.close()        