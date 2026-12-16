"""Async public product-listing scraper.

Same output as scraper.py, but pages are fetched concurrently with
asyncio + aiohttp. A semaphore caps concurrency and each request retries
with backoff, so the target site is not hammered.

Demo target: books.toscrape.com (a practice site built for scraping).
For client work, point BASE_URL at the agreed public category page and
adjust the selectors. Respect the target site's terms and rate limits.
"""
import asyncio
import csv
from urllib.parse import urljoin

import aiohttp
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/page-{page}.html"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; PortfolioAsyncScraper/1.0)"}
OUTPUT = "products_async.csv"
MAX_PAGES = 3
CONCURRENCY = 3
RETRIES = 3


def parse_page(html, page_url):
    soup = BeautifulSoup(html, "html.parser")
    rows = []
    for card in soup.select("article.product_pod"):
        rows.append({
            "title": card.select_one("h3 a")["title"].strip(),
            "price": card.select_one(".price_color").get_text(strip=True),
            "rating": card.select_one(".star-rating")["class"][-1],
            "url": urljoin(page_url, card.select_one("h3 a")["href"]),
        })
    return rows


async def fetch_page(client, semaphore, page):
    url = BASE_URL.format(page=page)
    async with semaphore:
        for attempt in range(RETRIES):
            try:
                async with client.get(url, headers=HEADERS, timeout=aiohttp.ClientTimeout(total=20)) as response:
                    response.raise_for_status()
                    return parse_page(await response.text(encoding="utf-8"), url)
            except aiohttp.ClientError:
                if attempt == RETRIES - 1:
                    raise
                await asyncio.sleep(2 ** attempt)


async def main():
    semaphore = asyncio.Semaphore(CONCURRENCY)
    async with aiohttp.ClientSession(trust_env=True) as client:
        pages = await asyncio.gather(
            *(fetch_page(client, semaphore, page) for page in range(1, MAX_PAGES + 1))
        )

    seen, products = set(), []
    for rows in pages:
        for row in rows:
            if row["url"] not in seen:
                seen.add(row["url"])
                products.append(row)

    with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "price", "rating", "url"])
        writer.writeheader()
        writer.writerows(products)
    print(f"Saved {len(products)} products to {OUTPUT}")


if __name__ == "__main__":
    asyncio.run(main())
