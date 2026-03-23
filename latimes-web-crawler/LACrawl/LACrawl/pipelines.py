# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import csv

class csvWritePipeline:
    def open_spider(self, spider):
        rootSite = spider.allowed_domains[0]
        if rootSite.startswith("www."):
            rootSite = rootSite[4:]
        if rootSite.endswith(".com"):
            rootSite = rootSite[:-4]
            
        self.fetchFile = open(f'fetch_{rootSite}.csv', 'w', newline='', encoding='utf-8')
        self.visitFile = open(f'visit_{rootSite}.csv', 'w', newline='', encoding='utf-8')
        self.urlsFile = open(f'urls_{rootSite}.csv', 'w', newline='', encoding='utf-8')
        
        self.fetchWriter = csv.writer(self.fetchFile)
        self.visitWriter = csv.writer(self.visitFile)
        self.urlsWriter = csv.writer(self.urlsFile)
        
        self.fetchWriter.writerow(['URL', 'Status'])
        self.visitWriter.writerow(['URL', 'Size(Bytes)', 'NumOutlinks', 'ContentType'])
        self.urlsWriter.writerow(['URL', 'IndicatorStatus'])
    
    def close_spider(self, spider):
        self.fetchFile.close()
        self.visitFile.close()
        self.urlsFile.close()
    
    def process_item(self, item, spider):
        if 'Fetch' in item:
            data = item['Fetch']
            self.fetchWriter.writerow([data['url'], data['status']])
        elif 'Visit' in item:
            data = item['Visit']
            self.visitWriter.writerow([data['success_url'], data['size'], data['noOutlinks'], data['contentType']])
        elif 'URLs' in item:
            data = item['URLs']
            self.urlsWriter.writerow([data['url'], data['indicatorStatus']])
        return item

