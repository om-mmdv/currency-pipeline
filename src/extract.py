"""Step 1: extract exchange rates from the Frankfurter API."""
import requests

BASE_URL = "https://api.frankfurter.dev/v1"


def fetch_rates(start_date: str, base: str = "USD",
                symbols: str = "EUR,GBP,TRY,JPY") -> dict:
    """Return daily rates from start_date until today."""
    url = f"{BASE_URL}/{start_date}.."
    params = {"base": base, "symbols": symbols}
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()  # stop with a clear error if the API fails
    return response.json()


if __name__ == "__main__":
    data = fetch_rates("2026-11-01")
    print(data)
