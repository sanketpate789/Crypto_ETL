from dotenv import load_dotenv
import os 

load_dotenv()
API_KEY =os.getenv("TWELVEDATA_API_KEY")

DB_CONFIG = {
    "host":os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT"),
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password" :os.getenv("DB_PASSWORD")
}
## business Settings 
COINS =[
    "BTC/USD", "ETH/USD", "USDT/USD", "XRP/USD", "BNB/USD", 
    "USDC/USD", "SOL/USD", "TRX/USD", "DOGE/USD", "HYPE/USD", 
    "LEO/USD", "ADA/USD", "BCH/USD", "LINK/USD", "XMR/USD", 
    "ZEC/USD", "USDe/USD", "CC/USD", "DAI/USD", "XLM/USD"
]
BASE_URL="https://api.twelvedata.com/time_series"
OUTPUT_SIZE=5000
TIME_INTERVAL="1day"
SAVE_PROCESSED = False

##SMTP (Simple Mail Transfer Protocol)
SMTP_HOST=os.getenv("SMTP_HOST")
SMTP_PORT=os.getenv("SMTP_PORT")
MAIL_USERNAME=os.getenv("MAIL_USERNAME")
MAIL_PASSWORD=os.getenv("MAIL_PASSWORD")
MAIL_FROM_ADDRESS=os.getenv("MAIL_FROM_ADDRESS")
MAIL_TO_ADDRESS = os.getenv("MAIL_TO_ADDRESS")
PIPELINE_NAME  = "Crypto ETL Pipeline"

# S3 Configuration
S3_BUCKET_NAME = os.getenv('S3_BUCKET_NAME')
S3_RAW_PREFIX = "raw/"
S3_PROCESSED_PREFIX = "processed/"
USE_S3 = True   

