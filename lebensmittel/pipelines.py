from itemadapter import ItemAdapter
import json

class LebensmittelPipeline:

    def open_spider(self, spider):
        self.file = open("articles.json", "w", encoding="utf-8")
        self.file.write("[")
        self.first_item = True

    def close_spider(self, spider):
        self.file.write("]")
        self.file.close()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        if not self.first_item:
            self.file.write(",\n")
        else:
            self.first_item = False

        line = json.dumps(adapter.asdict(), ensure_ascii=False, indent=2)
        self.file.write(line)
        return item