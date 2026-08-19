# AI-Powered Market Research Assistant

An end-to-end pipeline that scrapes competitor pricing data, analyzes it, and
generates a client-ready PowerPoint report.

**Flow:** `scraper.py` → MySQL → `analyzer.py` (Pandas + Gemini) → `deck_builder.py` (python-pptx)

## Pipeline Steps

1. **Scrape** (`scraper.py`) — pulls competitor product data and saves it to a MySQL `competitors` table.
2. **Analyze** (`analyzer.py`) — computes pricing stats in Pandas, then sends the validated numbers to Gemini for a strategic write-up (returned as structured JSON).
3. **Build Deck** (`deck_builder.py`) — turns the findings into a 5-slide `.pptx` report with a pricing chart.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# then fill in your own values in .env
```

Required environment variables (set in `.env`, never committed):

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | API key for the Gemini API |
| `DB_PASSWORD` | Password for the local MySQL `root` user |

You'll also need a local MySQL instance with a `competitive_intelligence` database (see `db_config.py`).

## Usage

```bash
python main.py              # scrape fresh data, then analyze + build deck
python main.py --no-scrape  # skip scraping, reuse existing DB data
```

Output: `market_report.pptx` in the project root. A sample generated report is included in this repo for reference.
