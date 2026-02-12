
import json
from datetime import datetime
import boto3
from botocore.client import Config

class MinioPipeline:
    def __init__(self, aws_access_key_id, aws_secret_access_key, endpoint_url, bucket_name):
        self.s3_client = boto3.client(
            's3',
            endpoint_url='http://minio:9000', 
            aws_access_key_id='minioadmin',
            aws_secret_access_key='minioadmin',
            config=Config(signature_version='s3v4')
        )

        self.bucket_name = bucket_name or "ebaymedical-raw"
        
        self.items = []

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            aws_access_key_id=crawler.settings.get('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=crawler.settings.get('AWS_SECRET_ACCESS_KEY'),
            endpoint_url=crawler.settings.get('AWS_ENDPOINT_URL'),
            bucket_name=crawler.settings.get('AWS_BUCKET_NAME')
        )

    def process_item(self, item, spider):
   
        self.items.append(item)
        return item

    def close_spider(self, spider):
 
        
        if not self.items:
            print("No items were scraped, skipping upload.")
            return

        timestamp = datetime.now().strftime('%Y-%m-%dT%H-%M-%S')
        object_name = f"{spider.name}/batch_data_{timestamp}.json"
        
        content = json.dumps(self.items, indent=2)

        print(f"🌊 Uploading {len(self.items)} items to MinIO: {object_name}")
        self.s3_client.put_object(
            Bucket=self.bucket_name,
            Key=object_name,
            Body=content,
            ContentType='application/json'
        )