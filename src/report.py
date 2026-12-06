"""Build a short text report from the database and send it to Telegram."""
import os
import sqlite3

import pandas as pd
import requests
from dotenv import load_dotenv

from load import DB_PATH

load_dotenv()


def build_report() -> str:
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql("SELECT date, currency, rate FROM rates ORDER BY date", conn)

    lines = [f"USD exchange rates on {df['date'].max()}"]
    for currency, group in df.groupby("currency"):
        group = group.sort_values("date")
        last = group["rate"].iloc[-1]
        previous = group["rate"].iloc[-2]
        change = (last / previous - 1) * 100
        lines.append(
            f"{currency}: {last:.4f} ({change:+.2f}% vs previous day) "
            f"| period {group['rate'].min():.4f}-{group['rate'].max():.4f}"
        )
    return "\n".join(lines)


def send(text: str) -> None:
    token = os.environ["TELEGRAM_BOT_TOKEN"].strip()
    chat_id = os.environ["TELEGRAM_CHAT_ID"].strip()
    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data={"chat_id": chat_id, "text": text},
        timeout=30,
    )
    if not response.ok:
        raise SystemExit(f"Telegram error {response.status_code}: {response.text}")


if __name__ == "__main__":
    report = build_report()
    print(report)
    send(report)
    print("Sent to Telegram")


