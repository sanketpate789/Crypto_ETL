import pandas as pd 
from logger import get_logger
from config import SAVE_PROCESSED, USE_S3, S3_BUCKET_NAME, S3_PROCESSED_PREFIX 
import os
# Import our helper
from utils.s3_utils import upload_to_s3

def transform_crypto(file_path2, symbol):
    logger = get_logger()
    processed_folder_path=os.path.join("Data","Processed")
    os.makedirs(processed_folder_path, exist_ok=True)
    safe_symbol = symbol.replace("/", "_")
    first_chunk=True
    processed_file_path = os.path.join(processed_folder_path,f"{safe_symbol}_processed.csv")
    logger.info(f"Starting transform for {symbol}")
    try: 
       chunk_iterator=pd.read_json(file_path2,lines=True,chunksize=1000)
       
       for chunk in chunk_iterator:
           chunk["datetime"] = pd.to_datetime(chunk["datetime"])
           for col in ["open","high","low","close"]:
               chunk[col] = chunk[col].astype(float)
           chunk["symbol"] = symbol
           chunk["ingested_at"] = pd.Timestamp.now()
           logger.debug(f"Transformed chunk of {len(chunk)} rows for {symbol}")        
           if SAVE_PROCESSED:
               chunk.to_csv(processed_file_path,mode="a",header=first_chunk,index=False)
               first_chunk=False
           yield chunk
        # --- S3 UPLOAD (AFTER LOOP FINISHES) ---
       if USE_S3 and SAVE_PROCESSED:
            s3_key = f"{S3_PROCESSED_PREFIX}{safe_symbol}_processed.csv"
            success = upload_to_s3(processed_file_path, s3_key, S3_BUCKET_NAME)
            if success:
                logger.info(f"S3: Processed data for {symbol} uploaded to Silver layer.")
            else:
                logger.warning(f"S3: Processed upload failed for {symbol}.")

         
       logger.info(f"Transform complete for {symbol}")               
    except Exception as e:
        logger.error(f"an exception occured while fetching the data {e}")
        
if __name__== "__main__":
    file_path = "Data/Raw/BTC_USD_raw.jsonl" 
    
    for chunk in transform_crypto(file_path,"BTC/USD"):
        print(chunk.dtypes)
        break
    
    df = pd.read_csv("Data/Processed/BTC_USD_processed.csv", nrows=5)
    print(df.dtypes)
    print(df.shape)
    print(df.head())
          
        
           
    
    
    
    
    
    
    
    


 
