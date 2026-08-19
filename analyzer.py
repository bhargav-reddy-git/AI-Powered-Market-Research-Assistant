import os
import json
import time
from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError
import pandas as pd
from db_config import engine

load_dotenv()

# --- CONFIGURATION ---
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found. Did you create a .env file?")
client = genai.Client(api_key=API_KEY)
# ---------------------


def run_competitive_analysis() -> dict:
    """
    Pulls competitor data from MySQL, computes pricing stats in Pandas,
    sends the validated numbers to Gemini for a strategic write-up, and
    returns a clean dict ready to hand to deck_builder.py.
    """
    print("📊 Pulling competitor data from MySQL...")
    df = pd.read_sql('SELECT * FROM competitors', con=engine)

    # 1. Analysis Layer: Compute baseline math via Pandas/SQL (never let the LLM do this math)
    avg_market_price = df['price'].mean()
    min_price = df['price'].min()
    max_price = df['price'].max()

    df['diff_from_avg_pct'] = ((df['price'] - avg_market_price) / avg_market_price) * 100

    print(f"\n[Computed Metrics]")
    print(f"• Market Average Price: ${avg_market_price:.2f}")
    print(f"• Price Range: ${min_price:.2f} - ${max_price:.2f}")

    market_table_str = df.to_string(columns=['product_name', 'price', 'description', 'diff_from_avg_pct'])

    # Ask Gemini for STRICT JSON so we can wire it straight into python-pptx
    prompt = f"""
    You are an expert Chief Pricing Officer and Competitive Intelligence Strategist.

    Here is the quantitative dataset containing pre-calculated pricing differences from the market average:
    {market_table_str}

    Market Benchmark Stats:
    - Average Price: ${avg_market_price:.2f}
    - Price Range: ${min_price:.2f} to ${max_price:.2f}

    Return your analysis as STRICT JSON only — no markdown fences, no preamble, no commentary.
    Use exactly this schema:

    {{
      "title": "Market Positioning Analysis",
      "subtitle": "One-line subtitle describing the scope of this report",
      "executive_summary": "2-3 sentence plain-language summary of the key findings",
      "positioning_gaps": ["bullet 1", "bullet 2", "bullet 3"],
      "recommendation": "One precise recommendation using this exact framing: 'Competitor [Name] is [underpriced/overpriced] by [X]% relative to its feature set and the market average; consider positioning our product at $[Y].'"
    }}
    """

    print("\n🤖 Sending analytical dataset to Gemini for strategic insights (with auto-retry)...")

    max_retries = 4
    response = None
    backoff_delay = 5

    for attempt in range(1, max_retries + 1):
        try:
            response = client.models.generate_content(
                model='gemini-3.7-flash',
                contents=prompt,
            )
            break
        except APIError as e:
            if e.code in [503, 429] and attempt < max_retries:
                print(f"⚠️ Server temporary load (Error {e.code}). Retrying in {backoff_delay}s (Attempt {attempt}/{max_retries})...")
                time.sleep(backoff_delay)
                backoff_delay *= 2
            else:
                raise e

    raw_text = response.text.strip()

    # Strip markdown fences if Gemini adds them despite instructions
    if raw_text.startswith("```"):
        raw_text = raw_text.split("```")[1]
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]
        raw_text = raw_text.strip()

    try:
        findings = json.loads(raw_text)
    except json.JSONDecodeError as e:
        print("\n❌ Failed to parse Gemini's response as JSON. Raw response was:")
        print(raw_text)
        raise e

    # Attach the computed pricing dict for the chart (real numbers, not LLM-generated)
    findings["pricing_data"] = dict(zip(df["product_name"], df["price"]))

    print("\n" + "=" * 50)
    print("      STRATEGIC RECOMMENDATION REPORT (parsed)     ")
    print("=" * 50)
    print(json.dumps(findings, indent=2))

    return findings


if __name__ == "__main__":
    run_competitive_analysis()