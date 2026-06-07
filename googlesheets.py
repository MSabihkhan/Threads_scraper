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

sheet = client.open("Threads_leads").sheet1

print(sheet.get_all_records())
print("Google Sheets connection successful! Ready to read/write data.")