# Quotes Web Scraper

A small command-line scraper that collects quotes, authors and tags from [quotes.toscrape.com](https://quotes.toscrape.com) and saves them as JSON and readable text.

## Source and why it is allowed

quotes.toscrape.com is a practice website built for learning web scraping, so scraping it is allowed. No personal data and no pages behind a login are collected.

## Scraping rules used

- Checks `robots.txt` before scraping and stops if the start page is not allowed
- Sends a descriptive `User-Agent` header
- Uses a 10 second timeout on every request
- Waits 1 second between pages (the program refuses a delay under 0.5 seconds on this site)
- Stops after a maximum number of pages (20 by default)
- If a request fails, keeps the quotes already collected instead of crashing
- Skips quotes with missing text or author, and keeps all selectors in one dictionary at the top of the file so they are easy to fix if the site changes

## Setup

```
pip3 install requests beautifulsoup4
```

## How to run

```
python3 scraper.py
```

Options:

```
python3 scraper.py --pages 3 --delay 1
```

| Option | Meaning | Default |
| --- | --- | --- |
| `--url` | Page to start from | https://quotes.toscrape.com/ |
| `--delay` | Seconds to wait between requests | 1 |
| `--pages` | Maximum pages to fetch | 20 |

## Output

- `quotes.json` : list of records with `text`, `author` and `tags`
- `quotes.txt` : numbered, human-readable version
- A summary printed in the terminal: number of quotes, unique authors, most quoted author and most common tag

Example JSON record:

```
{
  "text": "Example quote text",
  "author": "Example Author",
  "tags": ["life", "books"]
}
```
