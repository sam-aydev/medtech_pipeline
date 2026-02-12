import scrapy
from urllib.parse import urlencode
import json
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

class EbayMedicalSpider(scrapy.Spider):
    name = "ebay_medical"
    handle_httpstatus_list = [403, 500]

    def start_requests(self):
        base_url = "https://www.ebay.com/sch/i.html"
        params = {
            "_nkw": "patient monitor",
            "_ipg": "60",
        }
        target_url = f"{base_url}?{urlencode(params)}"
        
        # ScrapeOps Proxy Config
        payload = {
            'api_key': os.getenv('SCRAPEOPS_API_KEY'), 
            'url': target_url,
            'country': 'us',
            'residential': 'true', 
            'render_js': 'false', 
        }
        
        proxy_url = 'https://proxy.scrapeops.io/v1/?' + urlencode(payload)
        print(f"🚀 Sending request to: {target_url}")
        yield scrapy.Request(url=proxy_url, callback=self.parse)

    def parse(self, response):
        if response.status == 403:
            print("BLOCKED! ScrapeOps Error Message:", response.text)
            return

     
        cards = response.css('li.s-card')
        layout_type = "Card"

        if not cards:
            cards = response.css('li.s-item')
            layout_type = "List"
        
        print(f"✅ Connection Successful! Detected {layout_type} Layout. Found {len(cards)} items.")

        for item in cards:
           
            title = item.css('.s-card__title span::text').get() 
            if not title:
                title = item.css('.s-item__title span::text').get()
            if not title:
                title = item.css('.s-item__title::text').get() # Fallback

            if not title or "Shop on eBay" in title:
                continue

            price = item.css('.s-card__price::text').get()
            if not price:
                price = item.css('.s-item__price::text').get()

           
            link = item.css('a.s-card__link::attr(href)').get()
           
            if not link:
                link = item.css('a.s-item__link::attr(href)').get()

            
            bids = item.css('.s-item__bidCount::text').get()

            condition = item.css('.s-card__subtitle .su-styled-text::text').get()
            if not condition:
                condition = item.css('.s-item__subtitle .SECONDARY_INFO::text').get()
                
            seller_text = item.css('.su-card-container__attributes__secondary .primary.large::text').get()
            seller_rating = item.css('.su-card-container__attributes__secondary').get()
            seller_location = item.css('span:contains("Located in")::text').get()
            sold_count = item.css('span:contains("sold")::text').get()
            shipping = item.xpath('.//span[contains(text(), "Shipping") or contains(text(), "delivery")]/text()').get()


            yield {
                'name': title,
                'price': price,
                'condition': condition,
                'url': link,
                'seller_text': seller_text,
                'source': 'ebay',
                'shipping': shipping,
                'seller_location': seller_location,
                'sold_count': sold_count,
                'scraped_at': datetime.now().isoformat()
            }