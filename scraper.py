# Simple product scraper.
# I used books.toscrape.com here because it's made for practice.
# Change BASE_URL + selectors for another site.

import csv
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/page-{page}.html"
HEADERS = {"User-Agent": "Mozilla/5.0"}
MAX_PAGES = 3


def get_products(html, page_url):
    soup = BeautifulSoup(html, "html.parser")
    items = []

    for card in soup.select("article.product_pod"):
        items.append({
            "title": card.select_one("h3 a")["title"].strip(),
            "price": card.select_one(".price_color").text.strip(),
            "rating": card.select_one(".star-rating")["class"][-1],
            "url": urljoin(page_url, card.select_one("h3 a")["href"]),
        })
    return items


def main():
    products = []
    seen = set()

    for page in range(1, MAX_PAGES + 1):
        url = BASE_URL.format(page=page)
        r = requests.get(url, headers=HEADERS, timeout=20)
        r.raise_for_status()
        r.encoding = "utf-8"

        for item in get_products(r.text, url):
            if item["url"] in seen:
                continue
            seen.add(item["url"])
            products.append(item)

        time.sleep(1)  # don't hit the site too fast

    with open("products.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "price", "rating", "url"])
        writer.writeheader()
        writer.writerows(products)

    print("done:", len(products), "products saved")


if __name__ == "__main__":
    main()
