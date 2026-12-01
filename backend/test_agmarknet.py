import requests
import json

url = "https://api.agmarknet.gov.in/v1/dashboard-data/"

payload = {
    "dashboard": "marketwise_price_arrival",
    "date": "2026-09-24",
    "commodity": [65],
    "district": [259],
    "format": "json",
    "grades": [],
    "group": [6],
    "limit": 10,
    "market": [111],
    "state": 16,
    "variety": 100021
}

headers = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Origin": "https://agmarknet.gov.in",
    "Referer": "https://agmarknet.gov.in/",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/153.0.0.0 Safari/537.36 Edg/153.0.0.0"
    )
}

try:
    response = requests.post(
        url,
        json=payload,
        headers=headers,
        timeout=30
    )

    print("STATUS:", response.status_code)

    print("\nRESPONSE:")
    print(response.text)

except Exception as e:
    print("ERROR:", e)