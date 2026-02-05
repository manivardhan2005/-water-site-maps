import scrapy

class WaterCrawlerItem(scrapy.Item):
    url = scrapy.Field()
    parent_url = scrapy.Field()
    title = scrapy.Field()
    depth = scrapy.Field()
