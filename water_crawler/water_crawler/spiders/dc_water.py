import scrapy
from water_crawler.items import WaterCrawlerItem
from scrapy.spiders import CrawlSpider, Rule
from scrapy.linkextractors import LinkExtractor

class DcWaterSpider(scrapy.Spider):
    name = 'dc_water'
    allowed_domains = ['dcwater.com']
    start_urls = ['https://dcwater.com']

    def parse(self, response):
        yield WaterCrawlerItem(
            url=response.url,
            parent_url=response.meta.get('parent_url', ''),
            title=response.css('title::text').get('').strip(),
            depth=response.meta.get('depth', 0)
        )

        for link in LinkExtractor(allow_domains=self.allowed_domains).extract_links(response):
            yield scrapy.Request(
                link.url, 
                callback=self.parse,
                meta={'parent_url': response.url, 'depth': response.meta.get('depth', 0) + 1}
            )
