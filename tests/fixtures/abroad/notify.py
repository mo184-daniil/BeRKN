import os

import requests

TOKEN = os.environ["BOT_TOKEN"]
ADMIN_CHAT = os.environ["ADMIN_CHAT_ID"]


def alert(text):
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"chat_id": ADMIN_CHAT, "text": text})
