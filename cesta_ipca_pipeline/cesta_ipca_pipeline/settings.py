BOT_NAME = 'cesta_ipca_pipeline'
SPIDER_MODULES = ['cesta_ipca_pipeline.spiders']
NEWSPIDER_MODULE = 'cesta_ipca_pipeline.spiders'

ROBOTSTXT_OBEY = False
CONCURRENT_REQUESTS = 4

# Playwright (recomendado)
DOWNLOAD_HANDLERS = {
    "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
    "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
}
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"

ITEM_PIPELINES = {
    'cesta_ipca_pipeline.pipelines.CestaPipeline': 300,
}

PLAYWRIGHT_BROWSER_TYPE = "chromium"
PLAYWRIGHT_DEFAULT_NAVIGATION_TIMEOUT = 60000
PLAYWRIGHT_LAUNCH_OPTIONS = {"headless": True}