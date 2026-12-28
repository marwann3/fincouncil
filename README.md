# FinCouncil

A multi-agent investment and compliance committee. A supervisor delegates to three
specialists (compliance auditor, quantitative analyst, market researcher) and
produces a structured decision memo.

## Run locally

    python -m pip install .
    python main.py --case 0

Set `GROQ_API_KEY` in a `.env` file first.

## Run with Docker

    docker build -t fincouncil:v1 .
    docker run --rm --env-file .env fincouncil:v1