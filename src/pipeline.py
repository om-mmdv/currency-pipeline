"""Run the whole pipeline: extract -> transform -> quality check -> load."""
import logging
import sys
from datetime import date, timedelta

from extract import fetch_rates
from load import load
from transform import check_quality, to_dataframe

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("pipeline")


def run(days_back: int = 40) -> None:
    start = (date.today() - timedelta(days=days_back)).isoformat()
    log.info("Extracting rates since %s", start)
    payload = fetch_rates(start)

    df = to_dataframe(payload)
    log.info("Got %d rows", len(df))

    problems = check_quality(df)
    if problems:
        log.error("Quality check failed: %s", problems)
        sys.exit(1)  # a non-zero exit code makes schedulers mark the run as failed

    total = load(df)
    log.info("Done. The table now has %d rows", total)


if __name__ == "__main__":
    run()
