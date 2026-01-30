# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy
class ArticleItem(scrapy.Item):
    title = scrapy.Field()
    publication_date = scrapy.Field()
    abstract = scrapy.Field()
    fullcontext = scrapy.Field()
    url = scrapy.Field()
    document_id=scrapy.Field()
    fulltext=scrapy.Field()
    fulltext_content_type= scrapy.Field()
    seed_url=scrapy.Field()