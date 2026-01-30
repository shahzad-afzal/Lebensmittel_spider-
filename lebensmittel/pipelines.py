# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import json

class LebensmittelPipeline:

    def open_spider(self, spider):
        self.file = open("articles.json", "w", encoding="utf-8")
        self.file.write("[")  # start JSON array
        self.first_item = True

    def close_spider(self, spider):
        self.file.write("]")
        self.file.close()

    def process_item(self, item, spider):
        if not self.first_item:
            self.file.write(",\n")
        else:
            self.first_item = False
        line = json.dumps(dict(item), ensure_ascii=False, indent=2)
        self.file.write(line)
        return item