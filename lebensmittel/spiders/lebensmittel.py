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

    def clean_text(self, value):
        if not value:
            return ""
        return " ".join(value.split())

    def parse(self, response):
        # Different link selectors depending on which page we're on
        if "aktuell" in response.url:
            links = response.css("article > section > div a.card-link::attr(href)").getall()
        else:  # positionen page
            links = response.css("article > section > div > table a::attr(href)").getall()

        for link in links:
            yield response.follow(link, callback=self.parse_article, meta={"seed_url": response.url})

    def parse_article(self, response):
        # Skip non-HTML pages
        content_type = response.headers.get('Content-Type', b'').decode().lower()
        if 'text/html' not in content_type:
            return

        item = ArticleItem()
        seed_url = response.meta.get("seed_url", "")

        # --- Title ---
        if "aktuell" in seed_url:
            title = response.css("article > section > div > header > h1.headline::text").get()
        else:
            title = response.css("article > section > div > header > h1.positionpaper::text").get()
        item["title"] = self.clean_text(title)

        # --- Publication Date ---
        if "aktuell" in seed_url:
            pub_date = response.css("article > section > div time.time::text").get()
        else:
            pub_date = response.css("article time.date::text").get()
        if pub_date:
            pub_date = datetime.strptime(pub_date.strip(), "%d.%m.%Y").strftime("%Y-%m-%d")
        item["publication_date"] = self.clean_text(pub_date)

        # --- Abstract ---
        if "aktuell" in seed_url:
            abstract = response.css("article > section > div span.abstract::text").get()
        else:
            abstract = next((p for p in response.css("article p::text").getall() if p.strip()), "")
        item["abstract"] = self.clean_text(abstract)

        # --- Full Context ---
        context_parts = []
        if "aktuell" in seed_url:
            context_parts += response.css("article > section > div section.textandmedia-section p::text").getall()
            context_parts += response.css("article > section > div section.textandmedia-section h3::text").getall()
            context_parts += response.css("article > section > div section.textandmedia-section p+ul li::text").getall()
        else:
            context_parts += response.css("article > section ol > li::text").getall()
            context_parts += response.css("article > section > div p::text").getall()
            context_parts += response.css("article > section > div h3::text").getall()
        item["fullcontext"] = self.clean_text(" ".join(context_parts))

        # --- URL of the article ---
        item["url"] = self.clean_text(response.url)

        # --- Seed URL (listing page where article was found) ---
        item["seed_url"] = self.clean_text(seed_url)

        # --- Document ID (normalized URL) ---
        normalized = re.sub(r'\W+', '_', response.url.upper())
        item["document_id"] = self.clean_text(f"LEBENSMITTELVERBAND:{normalized}")

        # --- Fulltext (raw HTML of article content area) ---
        item["fulltext"] = self.clean_text(response.css("article>section>div ").get())

        # --- Fulltext content type ---
        item["fulltext_content_type"] = "text/html; charset=utf-8"

        yield item