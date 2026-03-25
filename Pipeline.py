from config import COINS
from Extract.Fetch_data import fetch_crypto
from Transform.transform_data import transform_crypto
from Load.Load import get_connection, create_table, load_chunk
from logger import get_logger
from utils.email_alert import send_alert

logger = get_logger()

def run_pipeline():
    logger.info("Pipeline started")
    conn = get_connection()
    create_table(conn)
    
    for symbol in COINS:
        file_path=fetch_crypto(symbol)
        if file_path is None:
            logger.warning(f"Skipping {symbol} — fetch failed")
            continue
            
        for chunk in transform_crypto(file_path,symbol):
            load_chunk(chunk,conn)
        
    conn.close()
    logger.info("Pipeline completed successfully")
    

if __name__ == "__main__":
   try:
       run_pipeline()   
   except Exception as e:
       logger.critical(f"Pipeline failed: {e} ")
       send_alert(str(e))         