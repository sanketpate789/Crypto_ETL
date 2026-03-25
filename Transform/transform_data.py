import pandas as pd 
from logger import get_logger
from config import SAVE_PROCESSED
import os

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
          
        
           
    
    
    
    
    
    
    
    


 
