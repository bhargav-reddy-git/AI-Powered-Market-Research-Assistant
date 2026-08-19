"""
Runs the full competitive intelligence pipeline end to end:
  1. Scrape competitor data -> MySQL         (scraper.py)
  2. Analyze data + get Gemini insights       (analyzer.py)
  3. Generate a client-ready PPTX report      (deck_builder.py)

Usage:
    python main.py            # scrape fresh data, then analyze + build deck
    python main.py --no-scrape  # skip scraping, reuse existing DB data
"""

import sys
from scraper import scrape_competitive_data
from analyzer import run_competitive_analysis
from deck_builder import build_deck


def main():
    skip_scrape = "--no-scrape" in sys.argv

    if not skip_scrape:
        scrape_competitive_data()
    else:
        print("⏭️  Skipping scrape step, using existing data in MySQL...")

    findings = run_competitive_analysis()
    build_deck(findings, output_path="market_report.pptx")


if __name__ == "__main__":
    main()