"""Print the chat id of everyone who wrote to the bot. The token is never printed."""
import os

import requests
from dotenv import load_dotenv

load_dotenv()
token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
print("Token found in .env:", bool(token) and token != "PASTE_TOKEN_HERE")

updates = requests.get(
    f"https://api.telegram.org/bot{token}/getUpdates", timeout=30
).json()
print("Telegram says ok =", updates.get("ok"), "|", updates.get("description", ""))

for item in updates.get("result", []):
    message = item.get("message")
    if message:
        print("chat id:", message["chat"]["id"], "| name:", message["chat"].get("first_name"))

if updates.get("ok") and not updates.get("result"):
    print("No messages yet: open your bot in Telegram, press Start, send 'hi', and run again.")
