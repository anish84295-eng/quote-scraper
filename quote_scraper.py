import json
import time

import requests
from bs4 import BeautifulSoup

START_URL = "https://quotes.toscrape.com/"
USER_AGENT = "Mozilla/5.0 (compatible; StudentQuoteScraper/1.0; InternCircle learning project)"
DELAY_SECONDS = 1      # polite pause between page requests
MAX_PAGES = 20         # safety limit so the loop can never run forever

# All CSS selectors in one place, so they are easy to fix if the site changes
SELECTORS = {
    "quote_box": "div.quote",
    "text": "span.text",
    "author": "small.author",
    "tag": "a.tag",
    "next_link": "li.next > a",
}


# Downloads one page and returns its HTML, or None if the request fails
def fetch_html(session, url):
    try:
        response = session.get(url, timeout=10)
        print(f"GET {url} -> status {response.status_code}")
        response.raise_for_status()
        return response.text
    except requests.RequestException as error:
        print(f"Request failed for {url}: {error}")
        return None


# Returns the stripped text of the first match, or an empty string if nothing matches
def safe_text(parent, selector):
    element = parent.select_one(selector)
    return element.get_text(strip=True) if element else ""


# Pulls every quote on one page into a list of dictionaries
def parse_quotes(soup):
    records = []
    for box in soup.select(SELECTORS["quote_box"]):
        text = safe_text(box, SELECTORS["text"]).strip("“”\"")
        if not text:
            continue
        records.append({
            "quote": text,
            "author": safe_text(box, SELECTORS["author"]) or "Unknown",
            "tags": [tag.get_text(strip=True) for tag in box.select(SELECTORS["tag"])],
        })
    return records


# Finds the absolute URL of the next page, or None on the last page
def find_next_page(soup, current_url):
    link = soup.select_one(SELECTORS["next_link"])
    if link and link.get("href"):
        return requests.compat.urljoin(current_url, link["href"])
    return None


# Visits page after page until there is no Next link (or the page limit is hit)
def scrape_all_pages():
    all_quotes = []
    url = START_URL
    pages = 0
    with requests.Session() as session:
        session.headers["User-Agent"] = USER_AGENT
        while url and pages < MAX_PAGES:
            html = fetch_html(session, url)
            if html is None:
                break
            soup = BeautifulSoup(html, "html.parser")
            page_quotes = parse_quotes(soup)
            all_quotes.extend(page_quotes)
            pages += 1
            print(f"  page {pages}: {len(page_quotes)} quotes")
            url = find_next_page(soup, url)
            if url:
                time.sleep(DELAY_SECONDS)
    return all_quotes


# Saves the quotes as pretty JSON and as a human-readable text file
def save_results(quotes, json_path="quotes.json", text_path="quotes.txt"):
    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(quotes, file, indent=2, ensure_ascii=False)
    with open(text_path, "w", encoding="utf-8") as file:
        for number, item in enumerate(quotes, start=1):
            file.write(f"{number}. \"{item['quote']}\"\n")
            file.write(f"   - {item['author']}\n")
            file.write(f"   Tags: {', '.join(item['tags']) or 'none'}\n\n")
    print(f"\nSaved {len(quotes)} quotes to {json_path} and {text_path}")


# Counts how often each value appears and returns the top one with its count
def most_frequent(values):
    counts = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    if not counts:
        return ("none", 0)
    return max(counts.items(), key=lambda pair: pair[1])


# Prints a short summary of what was collected
def print_summary(quotes):
    authors = [item["author"] for item in quotes]
    tags = [tag for item in quotes for tag in item["tags"]]
    top_author, author_count = most_frequent(authors)
    top_tag, tag_count = most_frequent(tags)
    print("\n===== Scraping Summary =====")
    print(f"Total quotes      : {len(quotes)}")
    print(f"Different authors : {len(set(authors))}")
    print(f"Most quoted author: {top_author} ({author_count} quotes)")
    print(f"Most common tag   : {top_tag} ({tag_count} times)")


def main():
    print("Scraping quotes politely from", START_URL)
    quotes = scrape_all_pages()
    if not quotes:
        print("No quotes were collected. Check your internet connection and try again.")
        return
    save_results(quotes)
    print_summary(quotes)


if __name__ == "__main__":
    main()
