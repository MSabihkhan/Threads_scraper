def url_generator(phrases: list[str]) -> list[tuple[str, str]]:
    """
    Converts a search phrase into a URL-encoded query string for Threads search.
    Example: "looking for web developer" -> "looking%20for%20web%20developer"
    """
    urls = []
    for term in phrases:
        encoded_term = term.replace(" ", "%20")
        target_url = f"https://www.threads.net/search?q={encoded_term}"
        target_url_recent = f"https://www.threads.net/search?q={encoded_term}&filter=recent"
        urls.append((target_url, target_url_recent))
        print(f"🕵️‍♂️ Generated URL for: '{term}' -> {target_url}")
        print(f"🕵️‍♂️ Generated URL for recent posts: '{term}' -> {target_url_recent}")
    return urls

