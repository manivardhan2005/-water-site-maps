import scrapy
from water_crawler.items import WaterCrawlerItem
from scrapy.linkextractors import LinkExtractor

class NwcSaSpider(scrapy.Spider):
    name = 'nwc_sa'
    allowed_domains = ['nwc.com.sa']
    start_urls = ['https://nwc.com.sa']

    def parse(self, response):
        yield WaterCrawlerItem(
            url=response.url,
            parent_url=response.meta.get('parent_url', ''),
            title=response.css('title::text').get('').strip(),
            depth=response.meta.get('depth', 0)
        )

        # NWC might have Arabic/English versions. We follow all valid links.
        for link in LinkExtractor(allow_domains=self.allowed_domains).extract_links(response):
            yield scrapy.Request(
                link.url, 
                callback=self.parse,
                meta={'parent_url': response.url, 'depth': response.meta.get('depth', 0) + 1}
            )
