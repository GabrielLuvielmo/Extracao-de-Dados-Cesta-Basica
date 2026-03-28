import scrapy


class ProductItem(scrapy.Item):
    category = scrapy.Field()      # arroz, feijao, oleo, etc.
    name = scrapy.Field()          # nome completo + marca
    price = scrapy.Field()         # preço float
    quantity_str = scrapy.Field()  # ex: "5kg", "900ml"
    url = scrapy.Field()
    scraped_at = scrapy.Field()