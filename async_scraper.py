# Async version of scraper.py
# Same output, but pages are fetched together with asyncio + aiohttp.
# I keep concurrency low (3) so the site doesn't get hammered.

import asyncio
import csv
from urllib.parse import urljoin

import aiohttp
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/page-{page}.html"
HEADERS = {"User-Agent": "Mozilla/5.0"}
MAX_PAGES = 3
CONCURRENCY = 3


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


async def fetch(session, sem, page):
    url = BASE_URL.format(page=page)

    async with sem:
        for attempt in range(3):
            try:
                timeout = aiohttp.ClientTimeout(total=20)
                async with session.get(url, headers=HEADERS, timeout=timeout) as r:
                    r.raise_for_status()
                    html = await r.text(encoding="utf-8")
                    return get_products(html, url)
            except aiohttp.ClientError:
                if attempt == 2:
                    raise
                await asyncio.sleep(2 ** attempt)  # small backoff, then retry


async def main():
    sem = asyncio.Semaphore(CONCURRENCY)

    async with aiohttp.ClientSession(trust_env=True) as session:
        tasks = [fetch(session, sem, page) for page in range(1, MAX_PAGES + 1)]
        pages = await asyncio.gather(*tasks)

    products = []
    seen = set()
    for items in pages:
        for item in items:
            if item["url"] in seen:
                continue
            seen.add(item["url"])
            products.append(item)

    with open("products_async.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "price", "rating", "url"])
        writer.writeheader()
        writer.writerows(products)

    print("done:", len(products), "products saved")


if __name__ == "__main__":
    asyncio.run(main())
