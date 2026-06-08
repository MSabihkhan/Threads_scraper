from helper import url_generator
from scraping import fetch_threads_pages , extract_leads
from lead_Scoring import classify_leads
from googlesheets import add_to_sheet


THREADS_QUERIES = [
    # Core buyer intent
    "need a website",
    "need a web developer",
    "looking for a web developer",
    "looking for a website developer",
    "need website for my business",
    "need someone to build my website",

    # Landing page specific
    "need a landing page",
    "looking for landing page",
    "need a landing page built",

    # Platform specific (high buyer intent)
    "need shopify developer",
    "need wordpress developer",
    "need webflow developer",

    # Explicit hiring signals
    "web developer wanted",
    "freelance web developer wanted",
    "hire a web developer",
    "need a developer for my website",
]

urls = url_generator(THREADS_QUERIES)
fetch_results = fetch_threads_pages(urls)
leads = extract_leads(fetch_results)
print(f"Total leads extracted: {len(leads)}")

results = classify_leads(leads)
add_to_sheet(results)
