from config import COINS
from Extract.Fetch_data import fetch_crypto
from Transform.transform_data import transform_crypto
from Load.Load import get_connection, create_table, load_chunk
from logger import get_logger
from utils.email_alert import send_alert

logger = get_logger()

def run_pipeline():
    logger.info("Pipeline started")
    conn = None
    
    try:
        conn = get_connection()
        create_table(conn)
        
        for symbol in COINS:
            try:
                logger.info(f"Processing {symbol}")
                
                file_path = fetch_crypto(symbol)
                if file_path is None:
                    continue
                
                for chunk in transform_crypto(file_path, symbol):
                    load_chunk(chunk, conn)
                
                logger.info(f"Finished {symbol}")

            except Exception as coin_err:
                logger.error(f"Error processing {symbol}: {coin_err}")
                continue

    except Exception as e:
        logger.critical(f"Pipeline crashed: {e}")
        send_alert(str(e))
    finally:
        if conn:
            conn.close()
            logger.info("Connection closed.")

if __name__ == "__main__":
    run_pipeline()