import scrapy
from cesta_ipca_pipeline.items import ProductItem
from urllib.parse import quote

class BasketSpider(scrapy.Spider):
    name = 'cesta_spider'
    allowed_domains = ['angeloni.com.br', 'giassi.com.br']

    supermarkets = {
        'angeloni': {
            'domain': 'angeloni.com.br',
            'base_search_url': 'https://www.angeloni.com.br/super/busca?q={}'
        },
        'giassi': {
            # o giassi n é tão bom assim pra essa atividade (pq ele precisa que tu insira o cep manualmente)
            # talvez o fort atacadista seja melhor, mas vou deixar assim por enquanto.
            'domain': 'giassi.com.br',
            'base_search_url': 'https://www.giassi.com.br/busca?q={}'
        },

        # da de adicionar mais supermercados aqui dps
    }

    searches = {
        'arroz': 'arroz 5kg',
        'feijao': 'feijao 2kg',
        'oleo': 'oleo de soja 900ml',
        'acucar': 'acucar 1kg',
        'cafe': 'cafe 500g',
        # bônus
        'macarrao': 'macarrao 1kg',
        'farinha': 'farinha de milho 500g OR farinha de mandioca 500g',
        'sal': 'sal 1kg',
    }

    def start_requests(self):
        for supermarket_name, info in self.supermarkets.items():
            for cat, query in self.searches.items():
                url = info['base_search_url'].format(quote(query))
                yield scrapy.Request(
                    url,
                    meta={
                        'playwright': True,
                        'playwright_page_methods': [
                            {'method': 'wait_for_selector', 
                             'args': ['div[class*="product"], article.product, div.product-card', 
                                      {'timeout': 30000}]}
                        ],
                        'category': cat,
                        'supermarket': supermarket_name
                    },
                    callback=self.parse
                )

    def parse(self, response):
        category = response.meta['category']
        supermarket = response.meta['supermarket']

        for product in response.css('div[class*="product"], article.product, div.product-card'):
            name = product.css('h2::text, h3::text, .product-name::text, .title::text').get(default='').strip()
            price_str = product.css('span.price::text, .price-current::text, .price::text, .preco::text').get(default='').strip()
            url = product.css('a::attr(href)').get()

            if not name or not price_str:
                continue

            try:
                price = float(price_str.replace('R$', '').replace('.', '').replace(',', '.').strip())
            except:
                continue

            quantity_str = next((s for s in ['5kg', '2kg', '900ml', '1kg', '500g'] if s in name.lower()), '1 un')

            item = ProductItem(
                category=category,
                name=f"[{supermarket.upper()}] {name}",   # marca o supermercado no nome
                price=price,
                quantity_str=quantity_str,
                url=response.urljoin(url) if url else '',
                scraped_at=None
            )
            yield item