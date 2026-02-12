import scrapy
from urllib.parse import urlencode
from datetime import datetime, timezone  
import json
import re
from dotenv import load_dotenv
import os

load_dotenv()

class AliexpressMedicalSpider(scrapy.Spider):
    name = "aliexpress_medical"
    handle_httpstatus_list = [403, 500]

    def start_requests(self):
        base_url = "https://www.aliexpress.com/wholesale"
        params = {
            "SearchText": "patient monitor",
            "catId": "0",
            "g": "y",
            "page": "1"
        }
        target_url = f"{base_url}?{urlencode(params)}"
        
        payload = {
            'api_key': os.getenv('SCRAPEOPS_API_KEY'), 
            'url': target_url,
            'country': 'us',
            'render_js': 'true',      
            'residential': 'true',    
            'wait': '5000', 
        }
        
        proxy_url = 'https://proxy.scrapeops.io/v1/?' + urlencode(payload)
        print(f" Sending request to AliExpress: {target_url}")
        yield scrapy.Request(url=proxy_url, callback=self.parse)

    def parse(self, response):
   
        pattern = r'window\._dida_config_\._init_data_\s*=\s*\{\s*data:\s*({.+?})\s*\n?\}\s*/\*!-->init-data-end'
        match = re.search(pattern, response.text, re.DOTALL)
        
        if not match:
            self.logger.error("Could not find the JSON data block in the page.")
            return
            
        try:
            raw_json = match.group(1)
            data = json.loads(raw_json)
         
            root_fields = data.get('data', {}).get('root', {}).get('fields', {})
            
            items = []
            if 'mods' in root_fields:
                 items = root_fields.get('mods', {}).get('itemList', {}).get('content', [])
            elif 'itemList' in root_fields: # Fallback just in case they switch it back
                 items = root_fields.get('itemList', {}).get('content', [])
            
            self.logger.info(f"JSON Extracted Successfully! Found {len(items)} items.")
            
            if not items:
                self.logger.info("No items were found in the JSON array, skipping upload.")
                return

            scraped_data = []
            
          
            for item in items:
                product_id = item.get('productId')
                if not product_id:
                    continue 
                    
                title = item.get('title', {}).get('displayTitle')
                price = item.get('prices', {}).get('salePrice', {}).get('formattedPrice')
                sold_count = item.get('trade', {}).get('tradeDesc') 
                
                scraped_data.append({
                    'name': title,
                    'price': price,
                    'condition': 'Brand New',
                    'url': f"https://www.aliexpress.com/item/{product_id}.html",
                    'seller_text': 'AliExpress Seller',
                    'source': 'aliexpress',
                    'shipping': None, 
                    'seller_location': 'Located in China',
                    'sold_count': sold_count,
                    'scraped_at': datetime.now(timezone.utc).isoformat()
                })

        
            if scraped_data:
                yield {"batch_data": scraped_data}
                
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse JSON: {e}")
        except Exception as e:
            self.logger.error(f"Unexpected error during parsing: {e}")