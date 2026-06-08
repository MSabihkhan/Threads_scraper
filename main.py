import time

from helper import url_generator
from scraping import fetch_threads_pages, extract_leads
from lead_Scoring import classify_leads
from googlesheets import add_to_sheet
from Resend import send_run_summary

THREADS_QUERIES = [
    "need a website",                  # highest volume, purest buyer signal
    "need a web developer",            # direct hire intent
    "looking for a web developer",     # most common buyer phrasing
    "need website for my business",    # business owner filter built in
    "need someone to build my website",# clear non-technical buyer
    "need a landing page",             # specific, low noise
    "need wordpress developer",        # platform-specific = serious buyer
    "need shopify developer",          # same
    "web developer wanted",            # explicit hiring language
    "need a webflow developer",        # growing platform, less saturated
]

def main():
    start = time.perf_counter()
    urls = url_generator(THREADS_QUERIES)
    fetch_results = fetch_threads_pages(urls)
    leads = extract_leads(fetch_results)
    print(f"Total leads extracted: {len(leads)}")

    results = classify_leads(leads)
    print("debug - lead classification")
    add_to_sheet(results)
    print("debug - Leads added to Google Sheet")
    end = time.perf_counter()
    total_time = end - start
    send_run_summary(
        hot=len(results["hot"]),
        warm=len(results["warm"]),
        sellers=len(results["sellers"]),
        discarded=len(results["discarded"]),
        total_time =  total_time)

if __name__ == "__main__":
    main()