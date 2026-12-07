# Currency Pipeline

![Daily currency report](https://github.com/om-mmdv/currency-pipeline/actions/workflows/daily.yml/badge.svg)

A small automated data pipeline. Every working day it downloads exchange rates from a public API, checks the data quality, stores the result in a database and sends a short report to Telegram. It runs on a schedule in the cloud, so no computer has to be switched on.

## What it does

1. **Extract**: downloads daily USD rates (EUR, GBP, JPY, TRY) from the Frankfurter API (European Central Bank data, no API key needed).
2. **Transform**: turns the nested JSON answer into a clean table (one row = one date + one currency).
3. **Quality checks**: stops the run if it finds missing values, duplicates, zero or negative rates, or suspicious daily jumps above 5%.
4. **Load**: saves the data into SQLite. The table has a primary key (date, base, currency), so running the pipeline twice never creates duplicates (it is idempotent).
5. **Report**: builds a text summary (latest rate, change vs previous day, range for the period) and sends it to Telegram through the Bot API.
6. **Schedule**: GitHub Actions runs everything Monday to Friday at 05:00 UTC (09:00 in Baku). Bot credentials are stored as repository secrets, never in the code.

## Project structure

    src/
      extract.py     download rates from the API
      transform.py   build the table and run data quality checks
      load.py        write to SQLite (idempotent)
      report.py      build and send the Telegram report
      pipeline.py    run extract, transform, checks and load in order
    .github/workflows/daily.yml   the schedule
    .env.example                  template for local credentials
    requirements.txt

## Run it locally

Create a virtual environment and install the packages:

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt

Create a Telegram bot with @BotFather, copy `.env.example` to `.env` and fill in the bot token and your chat id. Then:

    python src/pipeline.py
    python src/report.py

## Design decisions

- **Fail loudly**: if the quality check fails, the pipeline exits with a non-zero code, so the scheduler marks the run as failed instead of sending bad numbers.
- **Idempotent load**: re-running a day updates rows instead of duplicating them.
- **Secrets outside the code**: `.env` locally, repository secrets on GitHub.

## Limitations

- The European Central Bank publishes rates on working days only, so weekends have no data.
- GitHub Actions starts from a clean machine on every run, so the SQLite file is not kept between runs. The pipeline re-downloads the last 40 days each time, which keeps the report correct but does not build a long history. A hosted database (for example PostgreSQL) would solve this.
- The API version used (v1) is marked as deprecated by its authors but still works.

## Data source

[Frankfurter API](https://frankfurter.dev/v1/): free exchange rates based on European Central Bank data.
