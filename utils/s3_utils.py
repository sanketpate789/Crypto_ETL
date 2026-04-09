import boto3
import os
from logger import get_logger
from botocore.exceptions import ClientError

logger = get_logger()

def upload_to_s3(local_path,s3_key,bucket_name):
    """
    Uploads a local file to an S3 bucket.
    s3_key is the 'path' inside the bucket (e.g., 'raw/BTC_raw.json')
    """
    s3_client = boto3.client('s3')
    try:
        s3_client.upload_file(local_path, bucket_name, s3_key)
        logger.info(f"Successfully uploaded {local_path} to s3://{bucket_name}/{s3_key}")
        return True
    except ClientError as e:
        logger.error(f"Failed to upload to S3: {e}")
        return False

def download_from_s3(s3_key, local_path, bucket_name):
    """
    Downloads a file from S3 to a local path.
    """
    s3_client = boto3.client('s3')
    try:
        s3_client.download_file(bucket_name, s3_key, local_path)
        logger.info(f"Successfully downloaded s3://{bucket_name}/{s3_key} to {local_path}")
        return True
    except ClientError as e:
        logger.error(f"Failed to download from S3: {e}")
        return False
