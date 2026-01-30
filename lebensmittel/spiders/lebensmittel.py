import scrapy
from lebensmittel.items import ArticleItem
from datetime import datetime
import re

class LebensmittelSpider(scrapy.Spider):
    name = "lebensmittel"
    allowed_domains = ["lebensmittelverband.de"]
    start_urls = [
        "https://www.lebensmittelverband.de/de/aktuell",
        "https://www.lebensmittelverband.de/de/verband/positionen"
    ]

    def parse(self, response):
        # Single universal selector for both layouts
        links = response.css("article > section > div a::attr(href)").getall()

        for link in links:
            yield response.follow(link, callback=self.parse_article, meta={"seed_url": response.url})

    def parse_article(self, response):
        # Skip non-HTML pages
        content_type = response.headers.get('Content-Type', b'').decode().lower()
        if 'text/html' not in content_type:
            return

        item = ArticleItem()
        seed_url = response.meta.get("seed_url")

        # --- Title ---
        title = response.css("article > section > div > header > h1::text").get()
        item["title"] = title

        # --- Publication Date ---
        if "aktuell" in seed_url:
            pub_date = response.css("article > section > div time.time::text").get()
        else:
            pub_date = response.css("article time.date::text").get()
        if pub_date:
            pub_date = datetime.strptime(pub_date.strip(), "%d.%m.%Y").isoformat()
        item["publication_date"] = pub_date

        # --- Abstract ---
        abstract = response.css("article > section > div span.abstract::text").get() \
            or next((p for p in response.css("article p::text").getall() if p.strip()), "")
        item["abstract"] = " ".join(abstract.split()) if abstract else ""
        # --- URL of the article ---
        item["url"] = response.url

        # --- Seed URL (listing page where article was found) ---
        item["seed_url"] = seed_url

        # --- Document ID (normalized URL) ---
        normalized = re.sub(r'\W+', '_', response.url.upper())
        item["document_id"] = f"LEBENSMITTELVERBAND:{normalized}"

        # --- Fulltext (raw HTML of article content area) ---
        if "aktuell" in seed_url:
            item["fulltext"] = response.css("article>section .textandmedia-section>div.inside").get()

        else:
            item["fulltext"] = response.css("article>section>div .text").get()
        # --- Fulltext content type ---
        item["fulltext_content_type"] = "text/html; charset=utf-8"

        yield item