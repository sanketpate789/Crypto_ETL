import logging
import watchtower
import boto3

def get_logger():
    # Keep the name consistent with your existing code
    logger = logging.getLogger("crypto_etl")
    logger.setLevel(logging.DEBUG)
    
    # This check is crucial so we don't attach multiple handlers 
    # every time the script calls get_logger()
    if not logger.handlers:
        # 1. Console Handler (for your terminal)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # 2. CloudWatch Handler (Replaces your FileHandler)
        # It creates a log group called 'Crypto-ETL' in your AWS Console
        cw_handler = watchtower.CloudWatchLogHandler(
            log_group="Crypto-ETL-Production",
            log_stream_name="Daily-Pipeline-Run"
        )
        cw_handler.setLevel(logging.DEBUG)
        
        # Formatter
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        console_handler.setFormatter(formatter)
        cw_handler.setFormatter(formatter)
        
        # Add them to the logger
        logger.addHandler(console_handler)
        logger.addHandler(cw_handler)
        
    return logger