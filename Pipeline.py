from config import COINS
from Extract.Fetch_data import fetch_crypto
from Transform.transform_data import transform_crypto
from Load.Load import get_connection, create_table, load_chunk
from logger import get_logger
from utils.email_alert import send_alert
import shutil
import os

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
            cleanup_local_data()
            conn.close()
            logger.info("Connection closed.")
            
def cleanup_local_data():
    data_dir = 'data/'
    if os.path.exists(data_dir):
        # This wipes the folder and everything inside
        shutil.rmtree(data_dir)
        # Recreate the folder so it's ready for the next run
        os.makedirs(data_dir)
        print("!!! DELETING LOCAL FILES NOW !!!")
        logger.info("Local data directory cleaned and optimized.")          

if __name__ == "__main__":
    run_pipeline()