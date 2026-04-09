import requests
import json
import os
from config import API_KEY,BASE_URL,OUTPUT_SIZE,TIME_INTERVAL,USE_S3,S3_BUCKET_NAME,S3_RAW_PREFIX
from logger import get_logger
import ijson
from utils.s3_utils import upload_to_s3

def fetch_crypto(symbol):
    safe_symbol = symbol.replace("/", "_")
    logger = get_logger()
    Raw_folder = os.path.join("data","Raw")
    os.makedirs(Raw_folder,exist_ok=True)
    
    file_path = os.path.join(Raw_folder,f"{safe_symbol}_raw.json")
    
    
    params ={
        "symbol":symbol,
        "interval":TIME_INTERVAL,
        "outputsize":OUTPUT_SIZE,
        "apikey":API_KEY
    }
    logger.info(f"Data fetching from {symbol}. ")
    try:  
       with requests.get(BASE_URL,params=params,stream=True) as response:
           response.raise_for_status()
           with open(file_path,"wb") as f:
               for chunk in response.iter_content(chunk_size=8192):
                   f.write(chunk)
                   
       file_path2 = os.path.join(Raw_folder,f"{safe_symbol}_raw.jsonl")
       
       
       with open(file_path,"r") as f,open (file_path2,"w+") as f2:
           status = next(ijson.items(f,"status"))
           if status!="ok":
               logger.error("did not find the Appropate data in the response")
               return None  
           count=0
           f.seek(0)
           for record in ijson.items(f,"values.item"):
                f2.write(json.dumps(record)+"\n")
                count+=1
                        
       logger.info(f"Converted {count} record to jsonl for {symbol}")      
       
       if USE_S3:
           s3_key = f"{S3_RAW_PREFIX}{safe_symbol}_raw.jsonl"
           success = upload_to_s3(file_path2, s3_key, S3_BUCKET_NAME)
           if success:
                logger.info(f"S3: Raw data for {symbol} backed up to cloud.")
           else:
                logger.warning(f"S3: Backup failed for {symbol}, but local file exists.") 
       
                                       
    except requests.exceptions.HTTPError as e:
          logger.error(f"HTTP error while Fetching {symbol}: {e}")
          return None
    except requests.exceptions.ConnectionError:
        logger.error("Connection failed. Check your internet.")
        return None
    except requests.exceptions.Timeout:
        logger.error("Request timed out after 30 seconds.")
        return None
    except Exception as e:
        logger.error(f"Unknown exception as {e}")
        return None
    
    return file_path2        
    

if __name__ =="__main__":
    result = fetch_crypto("BTC/USD")
    print(result)       
    
       
    