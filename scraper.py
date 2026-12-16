"""Public product-listing scraper demo.

Extracts title, price, rating and product URL from a public catalogue,
handles pagination, removes duplicates and writes a clean CSV.

Demo target: books.toscrape.com (a practice site built for scraping).
For client work, point BASE_URL at the agreed public category page and
adjust the selectors. Respect the target site's terms and rate limits.
"""
import csv
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/page-{page}.html"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; PortfolioScraper/1.0)"}
OUTPUT = "products.csv"
MAX_PAGES = 3
DELAY_SECONDS = 1.0


def parse_page(html, page_url):
    soup = BeautifulSoup(html, "html.parser")
    rows = []
    for card in soup.select("article.product_pod"):
        title = card.select_one("h3 a")["title"].strip()
        price = card.select_one(".price_color").get_text(strip=True)
        rating = card.select_one(".star-rating")["class"][-1]
        link = urljoin(page_url, card.select_one("h3 a")["href"])
        rows.append({"title": title, "price": price, "rating": rating, "url": link})
    return rows


def main():
    seen, products = set(), []
    for page in range(1, MAX_PAGES + 1):
        url = BASE_URL.format(page=page)
        response = requests.get(url, headers=HEADERS, timeout=20)
        response.raise_for_status()
        response.encoding = 'utf-8'
        for row in parse_page(response.text, url):
            if row["url"] not in seen:
                seen.add(row["url"])
                products.append(row)
        time.sleep(DELAY_SECONDS)

    with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "price", "rating", "url"])
        writer.writeheader()
        writer.writerows(products)
    print(f"Saved {len(products)} products to {OUTPUT}")


if __name__ == "__main__":
    main()
