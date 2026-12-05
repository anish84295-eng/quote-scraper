# Quote Scraper

A Python web scraper that collects quotes, authors and tags from a practice website and saves them as JSON and readable text.
Project 04 – InternCircle Python Programming Internship.

## Source
**https://quotes.toscrape.com** – a website built specifically for people learning web scraping. Scraping it is allowed, and it contains no personal data and no login pages.

## Scraping rules I followed
- Only the practice site above is scraped
- A clear User-Agent header identifies the scraper as a student project
- Every request has a 10-second timeout
- The scraper waits 1 second between pages so the server is not overloaded
- A page limit (20) stops the loop from ever running forever
- Failed requests are caught and reported instead of crashing the program
- Missing elements are checked for `None` before reading their text

## Features
- Follows the **Next** link from page to page until the last page
- Extracts quote text, author and tags with BeautifulSoup CSS selectors
- All selectors are kept in one `SELECTORS` dictionary, so they are easy to update if the site changes
- Saves results to `quotes.json` (structured) and `quotes.txt` (readable)
- Prints a summary: total quotes, number of authors, most quoted author and most common tag

## How to run
```
pip install requests beautifulsoup4
python quote_scraper.py
```

## Output files
- `quotes.json` – list of records like:
```
{
  "quote": "The world as we have created it is a process of our thinking...",
  "author": "Albert Einstein",
  "tags": ["change", "deep-thoughts", "thinking", "world"]
}
```
- `quotes.txt` – numbered quotes with author and tags
