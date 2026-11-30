import argparse
import json
import sys
import time
from collections import Counter
from urllib import robotparser
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

START_URL = "https://quotes.toscrape.com/"
USER_AGENT = "InternCircle-learning-project (student scraper for practice site)"
TIMEOUT_SECONDS = 10
DEFAULT_DELAY = 1.0
DEFAULT_MAX_PAGES = 20
JSON_FILE = "quotes.json"
TEXT_FILE = "quotes.txt"

SELECTORS = {
    "quote": "div.quote",
    "text": "span.text",
    "author": "small.author",
    "tag": "a.tag",
    "next": "li.next a",
}


def build_session():
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    return session


def allowed_by_robots(session, url):
    parts = urlparse(url)
    robots_url = f"{parts.scheme}://{parts.netloc}/robots.txt"
    try:
        response = session.get(robots_url, timeout=TIMEOUT_SECONDS)
    except requests.RequestException:
        return True
    if response.status_code != 200:
        return True
    parser = robotparser.RobotFileParser()
    parser.parse(response.text.splitlines())
    return parser.can_fetch(USER_AGENT, url)


def fetch_soup(session, url):
    response = session.get(url, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    return BeautifulSoup(response.content, "html.parser")


def text_of(node):
    if node is None:
        return ""
    return node.get_text(strip=True)


def parse_quote(block):
    return {
        "text": text_of(block.select_one(SELECTORS["text"])).strip("\u201c\u201d"),
        "author": text_of(block.select_one(SELECTORS["author"])),
        "tags": [text_of(tag) for tag in block.select(SELECTORS["tag"])],
    }


def parse_page(soup, page_url):
    quotes = [parse_quote(block) for block in soup.select(SELECTORS["quote"])]
    quotes = [item for item in quotes if item["text"] and item["author"]]
    link = soup.select_one(SELECTORS["next"])
    next_url = urljoin(page_url, link["href"]) if link and link.get("href") else None
    return quotes, next_url


def scrape(start_url, delay, max_pages):
    session = build_session()
    if not allowed_by_robots(session, start_url):
        print("robots.txt does not allow scraping this site. Stopping.")
        return []
    collected = []
    url = start_url
    page_number = 0
    while url and page_number < max_pages:
        page_number += 1
        print(f"Page {page_number}: {url}")
        try:
            soup = fetch_soup(session, url)
        except requests.RequestException as error:
            print(f"  Request failed ({error}). Keeping the {len(collected)} quotes found so far.")
            break
        quotes, url = parse_page(soup, url)
        print(f"  Found {len(quotes)} quotes")
        collected.extend(quotes)
        if url and page_number < max_pages:
            time.sleep(delay)
    return collected


def save_json(quotes):
    with open(JSON_FILE, "w", encoding="utf-8") as handle:
        json.dump(quotes, handle, indent=2, ensure_ascii=False)


def save_text(quotes):
    with open(TEXT_FILE, "w", encoding="utf-8") as handle:
        for number, item in enumerate(quotes, start=1):
            handle.write(f"{number}. \u201c{item['text']}\u201d\n")
            handle.write(f"   - {item['author']}\n")
            if item["tags"]:
                handle.write(f"   Tags: {', '.join(item['tags'])}\n")
            handle.write("\n")


def print_report(quotes):
    authors = Counter(item["author"] for item in quotes)
    tags = Counter(tag for item in quotes for tag in item["tags"])
    top_author, author_count = authors.most_common(1)[0]
    print("\n===== Summary =====")
    print(f"Quotes collected  : {len(quotes)}")
    print(f"Unique authors    : {len(authors)}")
    print(f"Most quoted author: {top_author} ({author_count} quote(s))")
    if tags:
        top_tag, tag_count = tags.most_common(1)[0]
        print(f"Most common tag   : {top_tag} ({tag_count} times)")
    print(f"Saved to          : {JSON_FILE} and {TEXT_FILE}")


def read_arguments():
    parser = argparse.ArgumentParser(description="Polite scraper for quotes.toscrape.com")
    parser.add_argument("--url", default=START_URL, help="page to start from")
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY, help="seconds between requests")
    parser.add_argument("--pages", type=int, default=DEFAULT_MAX_PAGES, help="maximum pages to fetch")
    args = parser.parse_args()
    if args.delay < 0.5 and "toscrape.com" in args.url:
        parser.error("please keep --delay at 0.5 seconds or more")
    if args.pages < 1:
        parser.error("--pages must be at least 1")
    return args


def main():
    args = read_arguments()
    quotes = scrape(args.url, args.delay, args.pages)
    if not quotes:
        print("No quotes were collected.")
        sys.exit(1)
    save_json(quotes)
    save_text(quotes)
    print_report(quotes)


if __name__ == "__main__":
    main()
