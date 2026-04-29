import re
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    )
}


def fetch_price(url, selector):
    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        el = soup.select_one(selector)
        if not el:
            return None
        text = el.get_text()
        digits = re.sub(r"[^\d.]", "", text)
        return float(digits) if digits else None
    except Exception:
        return None
