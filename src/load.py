"""Step 3: save the clean table into a SQLite database."""
import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "rates.db"


def load(df: pd.DataFrame) -> int:
    """Insert rows. Running it twice does NOT create duplicates. Returns total rows in the table."""
    DB_PATH.parent.mkdir(exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS rates (
                date     TEXT NOT NULL,
                base     TEXT NOT NULL,
                currency TEXT NOT NULL,
                rate     REAL NOT NULL,
                PRIMARY KEY (date, base, currency)
            )
            """
        )
        rows = [
            (r.date.strftime("%Y-%m-%d"), r.base, r.currency, float(r.rate))
            for r in df.itertuples(index=False)
        ]
        # PRIMARY KEY + INSERT OR REPLACE = an existing row is updated, not duplicated
        conn.executemany("INSERT OR REPLACE INTO rates VALUES (?, ?, ?, ?)", rows)
        total = conn.execute("SELECT COUNT(*) FROM rates").fetchone()[0]
    return total
