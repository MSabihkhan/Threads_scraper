import gspread
from google.oauth2.service_account import Credentials
import os
import json
from dotenv import load_dotenv
load_dotenv()
scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds_dict = json.loads(os.environ["GOOGLE_CREDS_JSON"])
creds = Credentials.from_service_account_info(creds_dict, scopes=scope)
client = gspread.authorize(creds)

def add_to_sheet(data_dict):
    """
    Accepts the scraped threads data dictionary and appends to existing 
    worksheets ('Hot', 'Warm', 'Discarded', 'Sellers') dynamically.
    """
    spreadsheet = client.open("Threads_leads")
    print("Google Sheets connection successful! Processing morning run...")

    headers = ["Username", "Timestamp", "Post URL", "Text", "Likes", "Comments", "Reposts", "Shares", "Final Score"]

    # Explicit mapping to match the exact tab names shown in image_a6a42a.png
    tab_mapping = {
        'hot': 'Hot',
        'warm': 'Warm',
        'discarded': 'Discarded',
        'sellers': 'Sellers'
    }

    for tier_key, posts in data_dict.items():
        if not posts:
            continue
        
        # Get the clean worksheet title from our mapping
        worksheet_title = tab_mapping.get(tier_key, tier_key.capitalize())
        
        try:
            worksheet = spreadsheet.worksheet(worksheet_title)
            # Check if row 1 is empty to determine if headers are needed
            first_row = worksheet.row_values(1)
            is_empty = not any(first_row)
        except gspread.exceptions.WorksheetNotFound:
            # Fallback in case a tab accidentally gets deleted
            worksheet = spreadsheet.add_worksheet(title=worksheet_title, rows="1000", cols="9")
            is_empty = True
        
        # Add headers only if it's an empty sheet
        if is_empty:
            worksheet.append_row(headers)
        
        # Parse items for insertion
        rows_to_insert = []
        for post in posts:
            row = [
                post.get('username', ''),
                post.get('timestamp', ''),
                post.get('post_url', ''),
                post.get('text', ''),
                post.get('likes', 0),
                post.get('comments', 0),
                post.get('reposts', 0),
                post.get('shares', 0),
                post.get('final_score', 'N/A')
            ]
            rows_to_insert.append(row)
            
        # Append today's fresh data to the bottom of the list
        if rows_to_insert:
            worksheet.append_rows(rows_to_insert)
            print(f"-> Successfully appended {len(rows_to_insert)} fresh leads to the '{worksheet_title}' tab.")