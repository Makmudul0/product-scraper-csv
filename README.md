# Product Scraper to CSV

A clean, reusable Python scraper that extracts public product listings
(title, price, rating, URL), handles pagination, removes duplicates and
delivers a ready-to-use CSV.

## What it shows
- Pagination handling across catalogue pages
- Duplicate removal by product URL
- Polite crawling: custom user-agent, 1s delay between pages
- Clean CSV output with clear column headers

## Run it
```bash
pip install -r requirements.txt
python scraper.py
```
Output: `products.csv` (sample included in `sample_output.csv`).

## For client work
Point the scraper at an agreed public category page, adjust selectors,
and add fields (SKU, stock, image URL) as needed. Scheduled reruns and
Google Sheets delivery are available in my monitoring projects.

Public data only. No login, paywall or CAPTCHA bypass.
