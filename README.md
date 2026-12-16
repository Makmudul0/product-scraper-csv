# product-scraper-csv

Scrapes product listings (title, price, rating, link) and saves them to CSV.
Pagination + duplicate removal included.

Two versions:
- `scraper.py` — normal requests version
- `async_scraper.py` — asyncio + aiohttp, fetches pages together

## Run

```bash
pip install -r requirements.txt
python scraper.py
python async_scraper.py
```

Tested on books.toscrape.com (practice site). 3 pages = 60 products.
Sample output is in `sample_output.csv`.

To use on another site, change `BASE_URL` and the selectors in `get_products()`.
