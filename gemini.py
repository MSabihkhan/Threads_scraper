import google.generativeai as genai
import os
from dotenv import load_dotenv
load_dotenv()
    
genai.configure(api_key=os.getenv("GEMINI_API"))
model = genai.GenerativeModel("gemini-2.5-flash")

def generate_statements(prompt):
    response = model.generate_content(prompt)
    return response.text