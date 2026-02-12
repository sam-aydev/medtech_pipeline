BOT_NAME = "medtech_scraper"


SPIDER_MODULES = ["medtech_scraper.spiders"]
NEWSPIDER_MODULE = "medtech_scraper.spiders"


ROBOTSTXT_OBEY = False
CONCURRENT_REQUESTS = 5
DOWNLOAD_DELAY = 2 
COOKIES_ENABLED = False

DEFAULT_REQUEST_HEADERS = {
   'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
   'Accept-Language': 'en-US,en;q=0.9',
   'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
}

FEED_EXPORT_ENCODING = "utf-8"


ITEM_PIPELINES = {
   "medtech_scraper.pipelines.MinioPipeline": 300,
}
AWS_BUCKET_NAME = "ebaymedical-raw"