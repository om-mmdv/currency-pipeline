"""Show which bot the token belongs to and send one test message."""
import os

import requests
from dotenv import load_dotenv

load_dotenv()
token = os.environ["TELEGRAM_BOT_TOKEN"]
chat_id = os.environ["TELEGRAM_CHAT_ID"]

me = requests.get(f"https://api.telegram.org/bot{token}/getMe", timeout=30).json()
print("Bot username: @" + me["result"]["username"])

sent = requests.post(
    f"https://api.telegram.org/bot{token}/sendMessage",
    data={"chat_id": chat_id, "text": "Test message from currency-pipeline"},
    timeout=30,
).json()
print("Telegram accepted the message:", sent.get("ok"))
print("Sent to chat id:", chat_id)
