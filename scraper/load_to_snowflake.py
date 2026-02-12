import os
import json
import boto3
import snowflake.connector
from botocore.client import Config
from dotenv import load_dotenv

load_dotenv()

# --- CONFIGURATION ---
S3_ENDPOINT = "http://minio:9000"
S3_ACCESS_KEY = "minioadmin"
S3_SECRET_KEY = "minioadmin"
BUCKET_NAME = "ebaymedical-raw"

SF_USER = os.getenv('SNOWFLAKE_USER')
SF_PASSWORD = os.getenv('SNOWFLAKE_PASSWORD')
SF_ACCOUNT = os.getenv('SNOWFLAKE_ACCOUNT')
SF_WAREHOUSE = "COMPUTE_WH"
SF_DATABASE = "EBAYMEDICAL_DB"
SF_SCHEMA = "RAW"

def get_s3_client():
    return boto3.client('s3',
        endpoint_url=S3_ENDPOINT,
        aws_access_key_id=S3_ACCESS_KEY,
        aws_secret_access_key=S3_SECRET_KEY,
        config=Config(signature_version='s3v4')
    )

def get_snowflake_conn():
    return snowflake.connector.connect(
        user=SF_USER,
        password=SF_PASSWORD,
        account=SF_ACCOUNT,
        warehouse=SF_WAREHOUSE,
        database=SF_DATABASE,
        schema=SF_SCHEMA
    )

def create_tables(cs):
    print("🛠️  Ensuring tables exist...")
    
  
    cs.execute(f"""
        CREATE TABLE IF NOT EXISTS {SF_DATABASE}.{SF_SCHEMA}.RAW_EBAY_MEDICAL (
            id NUMBER IDENTITY(1,1),
            item_id STRING,
            name STRING,
            price STRING,
            condition STRING,
            shipping STRING,
            seller_text STRING,
            seller_location STRING,
            sold_count STRING,
            url STRING,
            source STRING,
            scraped_at TIMESTAMP_NTZ,
            filename STRING,
            loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
        )
    """)

    cs.execute(f"""
        CREATE TABLE IF NOT EXISTS {SF_DATABASE}.{SF_SCHEMA}.RAW_ALIEXPRESS_MEDICAL (
            id NUMBER IDENTITY(1,1),
            name STRING,
            price STRING,
            sold_count STRING,
            rating STRING,
            url STRING,
            source STRING,
            scraped_at TIMESTAMP_NTZ,
            filename STRING,
            loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
        )
    """)

def load_data():
    print("🚀 Starting Load to Snowflake...")
    
    s3 = get_s3_client()
    ctx = get_snowflake_conn()
    cs = ctx.cursor()

    create_tables(cs)
    
    response = s3.list_objects_v2(Bucket=BUCKET_NAME)
    if 'Contents' not in response:
        print("No files found in MinIO.")
        return

    count_ebay = 0
    count_ali = 0

    for file in response['Contents']:
        key = file['Key']
        print(f"   Processing {key}...")
        
        try:
            obj = s3.get_object(Bucket=BUCKET_NAME, Key=key)
            file_content = obj['Body'].read().decode('utf-8')
            json_data = json.loads(file_content)
        except Exception as e:
            print(f"⚠️ Error reading file {key}: {e}")
            continue
        
        # Ensure json_data is a list
        if not isinstance(json_data, list):
            json_data = [json_data]

        if "ebay_medical" in key or (len(json_data) > 0 and json_data[0].get('source') == 'ebay'):
            
            for item in json_data:
                sql = f"""
                    INSERT INTO {SF_DATABASE}.{SF_SCHEMA}.RAW_EBAY_MEDICAL 
                    (item_id, name, price, condition, shipping, seller_text, seller_location, sold_count, url, source, scraped_at, filename) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                params = (
                    item.get('item_id'),
                    item.get('name'),
                    item.get('price'),
                    item.get('condition'),
                    item.get('shipping'),
                    item.get('seller_text'),
                    item.get('seller_location') or item.get('location'), # Handle varied naming
                    item.get('sold_count'),
                    item.get('url'),
                    item.get('source', 'ebay'),
                    item.get('scraped_at'),
                    key
                )
                cs.execute(sql, params)
                count_ebay += 1

        elif "aliexpress_medical" in key or (len(json_data) > 0 and json_data[0].get('source') == 'aliexpress'):
            
            for item in json_data:
                sql = f"""
                    INSERT INTO {SF_DATABASE}.{SF_SCHEMA}.RAW_ALIEXPRESS_MEDICAL 
                    (name, price, sold_count, rating, url, source, scraped_at, filename) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """
                params = (
                    item.get('name'),
                    item.get('price'),
                    item.get('sold_count'),
                    item.get('rating'),
                    item.get('url'),
                    item.get('source', 'aliexpress'),
                    item.get('scraped_at'),
                    key
                )
                cs.execute(sql, params)
                count_ali += 1
            
    print(f"🎉 Loaded successfully! eBay Rows: {count_ebay}, AliExpress Rows: {count_ali}")
    cs.close()
    ctx.close()

if __name__ == "__main__":
    load_data()