from playwright.sync_api import sync_playwright
import time

def test_threads_connection(url):
    print("Launching browser...")
    with sync_playwright() as p:
        # Launching in headless=True because that's what we will use on GitHub Actions
        browser = p.chromium.launch(headless=True)
        
        # Emulate a real desktop browser window size
        context = browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        page = context.new_page()
        
        target_url = url
        print(f"Navigating to: {target_url}")
        
        # Go to the page and wait until the network becomes completely idle
        page.goto(target_url, wait_until="networkidle")
        
        # Give it an extra 3 seconds just in case components are rendering via JS
        time.sleep(10)
        content = page.content()
        browser.close()
        return content


from bs4 import BeautifulSoup # You can parse the raw page_content with BeautifulSoup for faster text processing

def extract_leads_from_html(html_content):
    soup = BeautifulSoup(html_content, "html.parser")
    leads = []
    
    # Each post on Threads sits inside this unique container
    posts = soup.find_all("div", {"data-pressable-container": "true"})
    
    for post in posts:
        try:
            # 1. Extract Username (Finds the profile link)
            user_elem = post.find("a", href=lambda href: href and href.startswith("/@"))
            username = user_elem.text.strip() if user_elem else "Unknown"
            
            # 2. Extract Post Content/Text
            # Threads puts the text inside specific nested spans in the body section
            text_container = post.find("div", class_="x1a6qonq")
            post_text = ""
            if text_container:
                # Gathers all text lines inside the post body
                post_text = " ".join([span.text.strip() for span in text_container.find_all("span") if span.text])
            
            # 3. Extract Post Link & Timestamp
            time_elem = post.find("time")
            post_url = ""
            timestamp = ""
            if time_elem:
                timestamp = time_elem.get("datetime", "")
                # The parent anchor tag contains the direct URL to that specific post
                parent_a = time_elem.find_parent("a")
                if parent_a and parent_a.get("href"):
                    post_url = f"https://www.threads.net{parent_a['href']}"

            # Filter out empty posts or pure ads if necessary
            if post_text:
                leads.append({
                    "username": username,
                    "timestamp": timestamp,
                    "post_url": post_url,
                    "text": post_text
                })
        except Exception as e:
            print(f"Skipped a broken post block: {e}")
            continue
            
    return leads

# Example Usage with your data:
# html_data = page.content()
# found_leads = extract_leads_from_html(html_data)
# print(found_leads)

if __name__ == "__main__":

    print(extract_leads_from_html(test_threads_connection("https://www.threads.net/search?q=need%20website")))
    