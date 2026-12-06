"""Step 2: turn the nested API answer into a clean table and check its quality."""
import pandas as pd

from extract import fetch_rates


def to_dataframe(payload: dict) -> pd.DataFrame:
    """One row = one date + one currency."""
    rows = []
    for date, rates in payload["rates"].items():
        for currency, rate in rates.items():
            rows.append({
                "date": date,
                "base": payload["base"],
                "currency": currency,
                "rate": rate,
            })
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    return df.sort_values(["currency", "date"]).reset_index(drop=True)


def check_quality(df: pd.DataFrame, max_daily_change: float = 0.05) -> list:
    """Return a list of problems. An empty list means the data looks fine."""
    problems = []

    if df.isna().any().any():
        problems.append("missing values found")

    if df.duplicated(["date", "currency"]).any():
        problems.append("duplicate rows found (same date and currency)")

    if (df["rate"] <= 0).any():
        problems.append("rates that are zero or negative")

    # A currency that moves more than 5% in one day is suspicious.
    change = df.groupby("currency")["rate"].pct_change().abs()
    jumps = df[change > max_daily_change]
    if not jumps.empty:
        problems.append(f"{len(jumps)} suspicious daily jumps above {max_daily_change:.0%}")

    return problems


if __name__ == "__main__":
    payload = fetch_rates("2026-11-01")
    df = to_dataframe(payload)
    print(df.head(8))
    print("Shape (rows, columns):", df.shape)

    problems = check_quality(df)
    print("Quality check:", problems if problems else "OK")
