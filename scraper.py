import requests
from bs4 import BeautifulSoup
import pandas as pd
from db_config import engine

def scrape_competitive_data():
    print("🚀 Starting scraping process...")
    
    # We will use a standard testing e-commerce site sandbox for demonstration
    url = "https://webscraper.io/test-sites/e-commerce/allinone/phones/touch"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"❌ Failed to fetch page. Status code: {response.status_code}")
        return
    
    soup = BeautifulSoup(response.text, "html.parser")
    
    # Find all product cards on the page
    product_cards = soup.find_all("div", class_="thumbnail")
    print(f"🔍 Found {len(product_cards)} products. Extracting details...")
    
    scraped_data = []
    
    for card in product_cards:
        # Extract title
        title_element = card.find("a", class_="title")
        product_name = title_element.text.strip() if title_element else "Unknown"
        
        # Extract price
        price_element = card.find("h4", class_="price")
        price_text = price_element.text.strip() if price_element else "$0.00"
        # Clean price string (e.g., "$24.99" -> 24.99)
        clean_price = float(price_text.replace("$", "").replace(",", ""))
        
        # Extract description
        desc_element = card.find("p", class_="description")
        description = desc_element.text.strip() if desc_element else ""
        
        # Extract ratings count
        review_element = card.find("p", class_="review-count")
        reviews_count = review_element.text.strip().split()[0] if review_element else "0"
        
        scraped_data.append({
            "product_name": product_name,
            "price": clean_price,
            "description": description,
            "reviews_count": int(reviews_count)
        })
        
    # Convert list into a Pandas DataFrame
    df = pd.DataFrame(scraped_data)
    print("\n📊 Scraped Data Preview:")
    print(df.head())
    
    # Save directly to your MySQL Database (from Step 2 & MySQL setup)
    try:
        df.to_sql('competitors', con=engine, if_exists='replace', index=False)
        print("\n✅ Success! Data scraped and saved directly to your MySQL 'competitors' table.")
    except Exception as e:
        print(f"\n❌ Error saving to MySQL: {e}")

if __name__ == "__main__":
    scrape_competitive_data()