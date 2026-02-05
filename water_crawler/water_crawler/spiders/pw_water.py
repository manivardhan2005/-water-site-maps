import scrapy
from water_crawler.items import WaterCrawlerItem
from scrapy_playwright.page import PageMethod

class PwWaterSpider(scrapy.Spider):
    name = 'pw_water'
    allowed_domains = ['princewilliamwater.org']
    start_urls = ['https://princewilliamwater.org']

    custom_settings = {
        'DOWNLOAD_HANDLERS': {
            "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
            "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
        },
        'PLAYWRIGHT_LAUNCH_OPTIONS': {
            'headless': True,
        }
    }

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(
                url,
                meta={
                    'playwright': True,
                    'playwright_include_page': True, 
                    'parent_url': '',
                    'depth': 0
                },
                callback=self.parse
            )

    async def parse(self, response):
        page = response.meta['playwright_page']
        
        # Get content
        title = await page.title()
        
        yield WaterCrawlerItem(
            url=response.url,
            parent_url=response.meta.get('parent_url', ''),
            title=title.strip(),
            depth=response.meta.get('depth', 0)
        )

        # Extract links using Playwright handle
        # Or we can just use response.css if the page content was fully loaded.
        # Playwright handler populates response.body, so we can use standard selectors often.
        # But for JS rendered links, we might need page methods.
        # Assuming static links for now but loaded via browser to pass WAF.
        
        # We need to be careful not to keep pages open indefinitely
        await page.close()

        # Follow links
        # Using standard extraction from the rendered body
        links = response.css('a::attr(href)').getall()
        for link in links:
            absolute_url = response.urljoin(link)
            if any(domain in absolute_url for domain in self.allowed_domains):
                yield scrapy.Request(
                    absolute_url,
                    callback=self.parse,
                    meta={
                        'playwright': True, 
                        'playwright_include_page': True,
                        'parent_url': response.url,
                        'depth': response.meta.get('depth', 0) + 1
                    }
                )
