import requests
import os
import time
import pandas as pd

# API tokens are read from the THENEWSAPI_TOKENS environment variable
# (comma-separated, so the script can switch tokens when a free-tier daily limit is reached).
# Example: export THENEWSAPI_TOKENS="token_one,token_two"
API_TOKENS = [t.strip() for t in os.environ.get("THENEWSAPI_TOKENS", "").split(",") if t.strip()]
if not API_TOKENS:
    raise SystemExit("Set THENEWSAPI_TOKENS first, e.g. export THENEWSAPI_TOKENS=\"your_token\"")

SEARCH_QUERY = '"Zohran Mamdani"' 


TARGET_DOMAINS = [
    'nytimes.com',          # The New York Times
    'cnn.com',              # CNN
    'foxnews.com',          # Fox News
    'washingtonpost.com',   # The Washington Post
    'wsj.com',              # The Wall Street Journal
    'nbcnews.com',          # NBC News
    'apnews.com',           # AP
    'cbc.ca',               # CBC News
    'thestar.com',          # Toronto Star
    'nypost.com',           # New York Post 
    'nydailynews.com'       # New York Daily News
]

DOMAINS_STRING = ','.join(TARGET_DOMAINS)
TARGET_COUNT = 600 
LIMIT_PER_PAGE = 3 
CSV_FILENAME = 'mamdani_whitelist_data.csv'

current_token_index = 0

def create_data_directory():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(current_dir, '..', 'data')
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    return data_dir

def get_current_token():
    if current_token_index < len(API_TOKENS):
        return API_TOKENS[current_token_index]
    return None

def switch_token():
    global current_token_index
    current_token_index += 1
    if current_token_index < len(API_TOKENS):
        print(f"\n⚠️ Token limit reached. Switching to Token #{current_token_index + 1}...")
        return True
    print("All tokens exhausted for today!")
    return False

def fetch_articles(page):
    base_url = "https://api.thenewsapi.com/v1/news/all"
    
    while True:
        token = get_current_token()
        if not token:
            return "ALL_TOKENS_USED"
            
        params = {
            'api_token': token,
            'search': SEARCH_QUERY,
            'language': 'en',
            'limit': LIMIT_PER_PAGE,
            'page': page,
            'domains': DOMAINS_STRING, 
            'published_after': '2025-11-01' 
        }
        
        try:
            response = requests.get(base_url, params=params)
            
            if response.status_code == 200:
                return response.json()
            
            elif response.status_code == 402 or response.status_code == 429:
                if not switch_token():
                    return "ALL_TOKENS_USED"
                time.sleep(1)
                continue 
            
            else:
                print(f"Error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            print(f"Request failed: {e}")
            return None

def main():
    data_dir = create_data_directory()
    csv_path = os.path.join(data_dir, CSV_FILENAME)
    
    all_articles = []
    start_page = 1
    
    if os.path.exists(csv_path):
        try:
            existing_df = pd.read_csv(csv_path)
            all_articles = existing_df.to_dict('records')
            start_page = (len(all_articles) // LIMIT_PER_PAGE) + 1
            print(f"Found existing data: {len(all_articles)} articles. Resuming from page {start_page}...")
        except:
            print("Existing file read error, starting fresh.")
    
    current_page = start_page
    print(f"Target Domains: {TARGET_DOMAINS}")
    print(f"Starting collection... (Target: {TARGET_COUNT})")

    while len(all_articles) < TARGET_COUNT:
        print(f"Fetching page {current_page} (Token #{current_token_index + 1})...", end=" ")
        
        data = fetch_articles(current_page)
        
        if data == "ALL_TOKENS_USED":
            break
            
        if not data or 'data' not in data or len(data['data']) == 0:
            print("No more articles found from these specific sources.")
            print("Hint: If you have very few articles, consider adding 'nypost.com' or 'nydailynews.com' to the list.")
            break
        
        new_articles = data['data']
        all_articles.extend(new_articles)
        print(f"Got {len(new_articles)} articles. Total: {len(all_articles)}")
        
        current_page += 1
        time.sleep(0.5) 

    if all_articles:
        df = pd.DataFrame(all_articles)
        cols = ['uuid', 'title', 'description', 'snippet', 'url', 'image_url', 'published_at', 'source', 'categories']
        cols = [c for c in cols if c in df.columns]
        df = df[cols]
        df.to_csv(csv_path, index=False, encoding='utf-8')
        print(f"\n Saved {len(df)} high-quality articles to {csv_path}")
        
        print("\nSource Distribution:")
        print(df['source'].value_counts())
    else:
        print("No articles collected.")

if __name__ == "__main__":
    main()