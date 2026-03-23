# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy
# Item class for all URLs obtained
class URLs(scrapy.Item):
    url = scrapy.Field()
    indicatorStatus = scrapy.Field()

# Item class for only 200 code URLs
class Visit(scrapy.Item):
    success_url = scrapy.Field()
    size = scrapy.Field()
    noOutlinks = scrapy.Field()
    contentType = scrapy.Field()

# Item class for fetch URLs
class Fetch(scrapy.Item):
    url = scrapy.Field()
    status = scrapy.Field()

