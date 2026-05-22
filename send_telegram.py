import requests

BOT_TOKEN = "8527919798:AAGl64wqaMLNhaL7Zo1BHQ1Yc2mAK4GOB4c"
CHAT_ID = "8144359760"

message = """
✅ Remote Role Finder Updated

385 jobs scraped
54 shortlisted
10 application-ready
10 top-priority
"""

url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

payload = {
    "chat_id": CHAT_ID,
    "text": message
}

response = requests.post(url, data=payload)

print(response.json())