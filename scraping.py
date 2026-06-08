from playwright.sync_api import sync_playwright
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup
import time
import random


def fetch_pair(pair: tuple, index: int, total: int) -> dict:
    """
    Fetches one (default_url, recent_url) pair.
    Each call gets its own browser instance — required for thread safety.
    """
    default_url, recent_url = pair

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )

        page_default = context.new_page()
        page_recent = context.new_page()

        try:
            print(f"[{index}/{total}] Fetching default: {default_url}")
            page_default.goto(default_url, wait_until="networkidle")
            time.sleep(random.uniform(4, 7))
            content_default = page_default.content()

            print(f"[{index}/{total}] Fetching recent: {recent_url}")
            page_recent.goto(recent_url, wait_until="networkidle")
            time.sleep(random.uniform(4, 7))
            content_recent = page_recent.content()

            return {
                "default_url": default_url,
                "recent_url": recent_url,
                "default": content_default,
                "recent": content_recent,
            }

        except Exception as e:
            print(f"[{index}/{total}] Failed — {e}")
            return {
                "default_url": default_url,
                "recent_url": recent_url,
                "default": None,
                "recent": None,
            }

        finally:
            browser.close()


def fetch_threads_pages(pairs: list[tuple]) -> list[dict]:
    """
    Accepts a list of tuples: [(default_url, recent_url), ...]
    Fetches 2 pairs concurrently using ThreadPoolExecutor.
    Returns list of dicts in original order.
    """
    total = len(pairs)
    results = [None] * total  # preserve original order

    print(f"Fetching {total} pairs with 2 threads...")

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = {
            executor.submit(fetch_pair, pair, i + 1, total): i
            for i, pair in enumerate(pairs)
        }

        for future in as_completed(futures):
            original_index = futures[future]
            try:
                results[original_index] = future.result()
            except Exception as e:
                print(f"Unexpected error for pair {original_index + 1}: {e}")
                results[original_index] = {
                    "default_url": pairs[original_index][0],
                    "recent_url": pairs[original_index][1],
                    "default": None,
                    "recent": None,
                }

    return results

def get_engagement_count(post, label):
    svg = post.find("svg", {"aria-label": label})
    if svg:
        count_span = svg.find_next(
            "span",
            class_=lambda c: c and "x1o0tod" in (c if isinstance(c, str) else " ".join(c))
        )
        if count_span:
            val = count_span.get_text(strip=True)
            return int(val) if val.isdigit() else 0
    return 0


def parse_post(post) -> dict | None:
    try:
        # USERNAME
        username = ""
        user_anchors = post.find_all("a", href=lambda h: h and h.startswith("/@") and "/post/" not in h)
        for anchor in user_anchors:
            text = anchor.get_text(strip=True)
            if text:
                username = text
                break

        # TIMESTAMP + POST URL
        timestamp = ""
        post_url = ""
        time_elem = post.find("time")
        if time_elem:
            timestamp = time_elem.get("datetime", "")
            parent_a = time_elem.find_parent("a")
            if parent_a and "/post/" in parent_a.get("href", ""):
                post_url = f"https://www.threads.net{parent_a['href']}"

        # POST TEXT
        post_text = ""
        text_container = post.find("div", class_="x1a6qonq")
        if text_container:
            paragraphs = text_container.find_all("div", class_="xat24cr")
            lines = [p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)]
            seen = []
            for line in lines:
                if not seen or line != seen[-1]:
                    seen.append(line)
            post_text = " ".join(seen)

        if not username or not post_text:
            return None

        return {
            "username": username,
            "timestamp": timestamp,
            "post_url": post_url,
            "text": post_text,
            "likes": get_engagement_count(post, "Like"),
            "comments": get_engagement_count(post, "Comment"),
            "reposts": get_engagement_count(post, "Repost"),
            "shares": get_engagement_count(post, "Share"),
        }

    except Exception as e:
        print(f"Skipped post: {e}")
        return None


def parse_html(html: str | None) -> list[dict]:
    if not html:
        return []
    soup = BeautifulSoup(html, "html.parser")
    posts = soup.find_all("div", {"data-pressable-container": "true"})
    results = []
    for post in posts:
        parsed = parse_post(post)
        if parsed:
            results.append(parsed)
    return results


def extract_leads(fetch_results: list[dict]) -> list[dict]:
    """
    Accepts output of fetch_threads_pages directly.
    Parses both default and recent HTML from each result,
    deduplicates by post_url, returns clean lead list.
    """
    seen_urls = set()
    all_leads = []

    for result in fetch_results:
        for key in ("default", "recent"):
            posts = parse_html(result.get(key))
            for post in posts:
                url = post["post_url"]
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    all_leads.append(post)

    print(f"Extracted {len(all_leads)} unique posts")
    return all_leads

# Example Usage with your data:
# html_data = page.content()
# found_leads = extract_leads_from_html(html_data)
# print(found_leads)

if __name__ == "__main__":
    pass
    