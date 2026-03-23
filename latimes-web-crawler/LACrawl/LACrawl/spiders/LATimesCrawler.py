import scrapy
import re
from urllib.parse import urlparse
from LACrawl.items import Fetch, Visit, URLs

class LATimesCrawler(scrapy.Spider):
    name = 'LATimes'
    # For your production run on LA Times, use latimes domains.
    # For testing, you can switch to another site.
    allowed_domains = ['www.latimes.com']
    start_urls = ['https://www.latimes.com']
    handle_httpstatus_all = True
    #HTTPERROR_ALLOWED_CODES = [300, 400, 500]
    
    # Regex to match allowed file types
    allowedFileRegEx = re.compile(r'\.(html?|pdf|docx?|jpe?g|png|gif)$', re.IGNORECASE)
    
    # File types to be crawled
    allowedContentTypes = [
        'text/html',
        'application/pdf',
        'application/msword', 
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'image/jpeg',
        'image/png',
        'image/gif'
    ]
    # Set your page limit (e.g., 20000 for full crawl; using a lower limit for testing)
    pageLimit = 100

    def __init__(self, *args, **kwargs):
        super(LATimesCrawler, self).__init__(*args, **kwargs)
        self.pageCount = 0

    def parse(self, response):
        # Increment page counter and close spider if limit reached
        self.pageCount += 1
        if self.pageCount >= self.pageLimit:
            self.crawler.engine.close_spider(self, reason="Reached page limit")
            return

        # --- Record Fetch item ---
        fetchURL = Fetch()
        fetchURL['url'] = response.url
        fetchURL['status'] = response.status
        yield {'Fetch': dict(fetchURL)}
        
        # --- Process Visit item if response is 200 ---
        contentType = response.headers.get('Content-Type', b'').decode('utf-8').lower()
        urlLower = response.url.lower()
        
        isAllowedContent = any(ct in contentType for ct in self.allowedContentTypes)
        isAllowedURLExtension = bool(self.allowedFileRegEx.search(urlLower))

        if 'text' in contentType or 'html' in contentType:
            outlinks = response.css('a::attr(href)').getall()
        else:
            outlinks = []       
       
        if response.status == 200 and (isAllowedContent or isAllowedURLExtension):
            visitURL = Visit()
            visitURL['success_url'] = response.url
            visitURL['size'] = len(response.body)
            visitURL['noOutlinks'] = len(outlinks)
            visitURL['contentType'] = contentType.split(';')[0]
            yield {'Visit': dict(visitURL)}
        
        # --- Process all discovered URLs ---
        links = response.css('a::attr(href)').getall()
        # Define extensions that indicate non-text content
        non_html_extensions = ('.jpg', '.jpeg', '.png', '.gif', '.pdf', '.doc', '.docx')
    
        for link in links:
            absoluteUrl = response.urljoin(link)
            domain = urlparse(absoluteUrl).netloc.lower()
    
            # For non-HTML content, allow crawling regardless of domain
            if urlparse(absoluteUrl).path.lower().endswith(non_html_extensions):
                urlIndicatorStatus = "OK"
                yield scrapy.Request(url=absoluteUrl, callback=self.parse)
            else:
                # For text/html pages, only follow if the domain contains "latimes.com"
                if "latimes.com" in domain:
                    urlIndicatorStatus = "OK"
                    yield scrapy.Request(url=absoluteUrl, callback=self.parse)
                else:
                    urlIndicatorStatus = "N_OK"
    
            discoveredURL = URLs()
            discoveredURL['url'] = absoluteUrl
            discoveredURL['indicatorStatus'] = urlIndicatorStatus
            yield {'URLs': dict(discoveredURL)}
