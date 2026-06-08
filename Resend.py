import resend
import os
from datetime import datetime

resend.api_key = os.getenv("RESEND_API_KEY")

def send_run_summary(hot, warm, sellers, discarded , total_time):
    total = hot + warm + sellers + discarded
    timestamp = datetime.now().strftime("%d %b %Y, %I:%M %p")

    resend.Emails.send({
        "from": "onboarding@resend.dev",  # works without domain verification
        "to": "786bublu@gmail.com",
        "subject": f"Lead Scraper Run — {timestamp}",
        "text": f"""
Lead Scraper Run Complete
─────────────────────────
Time      : {timestamp}
Total     : {total}

Breakdown
─────────────────────────
🔥 Hot       : {hot}
🌤 Warm      : {warm}
🏠 Sellers   : {sellers}
🗑 Discarded : {discarded}

─────────────────────────
time taken : {total_time:.2f} seconds
View Sheet: https://docs.google.com/spreadsheets/d/1jMcc-SyWJJXlj6LoMBF8XCjPAY-c8HuOM_CTGx625o0/edit?gid=0#gid=0
        """.strip()
    })

    print(f"[email] Summary sent — {total} leads")