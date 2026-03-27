import os
import time
import requests
from bs4 import BeautifulSoup
from flask import Flask
from threading import Thread

app = Flask(__name__)

# --- CONFIGURATION (Use Render Environment Variables) ---
TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
# The official Kerala PSC latest updates page
URL = "https://www.keralapsc.gov.in/latest-updates" 

@app.route('/')
def health_check():
    return "PSC Bot is active and running!", 200

def scrape_and_post():
    processed_updates = set() # To avoid duplicate posts in one session
    
    while True:
        try:
            print("Checking for PSC updates...")
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            response = requests.get(URL, headers=headers, timeout=15)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Finding the update items based on Kerala PSC website structure
            # Note: Site structures change; this targets the standard views-row class
            updates = soup.find_all('div', class_='views-row')
            
            for item in updates[:5]: # Check latest 5 items
                text_element = item.find('a')
                if text_element:
                    title = text_element.text.strip()
                    link = "https://www.keralapsc.gov.in" + text_element['href']
                    
                    if title not in processed_updates:
                        message = f"🔔 *New PSC Update*\n\n{title}\n\n🔗 [Read More]({link})"
                        send_telegram_msg(message)
                        processed_updates.add(title)
            
        except Exception as e:
            print(f"Error occurred: {e}")
        
        # Wait 1 hour before checking again (3600 seconds)
        time.sleep(3600)

def send_telegram_msg(message):
    api_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
        "disable_web_page_preview": False
    }
    requests.post(api_url, data=payload)

if __name__ == "__main__":
    # Start the scraper in a separate thread
    Thread(target=scrape_and_post).start()
    # Start the Flask web server
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
