import google.generativeai as genai
import os
from dotenv import load_dotenv
load_dotenv()
    
genai.configure(api_key=os.getenv("GEMINI_API"))
model = genai.GenerativeModel("gemini-2.5-flash")

def generate_statements(prompt):
    response = model.generate_content(prompt)
    return response.text


def generate_search_phrases(seed_keyword: str) -> list[str]:
    """
    Uses Gemini to expand a seed keyword into 10 high-intent social media 
    search queries used by buyers looking for services.
    """
    
    prompt = f"""
    You are an expert lead generation strategist. I am scraping Threads to find clients who want to buy or hire for: "{seed_keyword}".
    
    Generate exactly 10 realistic phrases or statements that a non-technical client, small business owner, or founder would actually type on social media when they are looking to hire or buy this service right now.
    
    Examples for inspiration: "looking for a web developer", "need a landing page", "website design recommendations", "anyone know a web designer tap in".
    
    CRITICAL INSTRUCTION: Return ONLY a raw comma-separated list of the 10 phrases. Do not number them, do not use bullet points, do not include introduction text, and do not wrap it in markdown code fences. 
    Format example: phrase one, phrase two, phrase three
    """
    
    try:
        # Using gemini-2.5-flash as it is blazing fast and perfect for text/structured generation tasks
        response = model.generate_content(prompt)
        
        # Clean up the response text and split by commas
        raw_text = response.text.strip()
        
        # Parse the comma-separated response into a clean Python list
        phrases = [phrase.strip() for phrase in raw_text.split(",") if phrase.strip()]
        
        # Slice to ensure exactly 10 items max
        return phrases[:10]
        
    except Exception as e:
        print(f"❌ Gemini API Call failed: {e}")
        # Return a fallback list so your scraper loop doesn't crash if the API hits a glitch
        return [f"need {seed_keyword}", f"looking for {seed_keyword}", f"hire {seed_keyword}"]

if __name__ == "__main__":
    #print("🧠 Querying Gemini for high-intent search variations...")
    #keywords = generate_search_phrases("website")
    
    #print("\n🎯 Top 10 Search Queries to feed into Playwright:")
    #for idx, kw in enumerate(keywords, 1):
     #   print(f"{idx}. {kw}")
    url_generator(["looking for web developer", "need a landing page", "website design recommendations", "anyone know a web designer tap in"])    
