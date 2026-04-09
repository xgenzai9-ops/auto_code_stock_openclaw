"""
Google News Collector for Vietnamese Stock Market Sentiment Analysis
"""
import requests
from bs4 import BeautifulSoup
import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GoogleNewsCollector:
    """Collects news articles related to Vietnamese stock market from Google News"""
    
    def __init__(self):
        self.base_url = "https://news.google.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
    def search_vietnamese_stock_news(self, query: str = "thị trường chứng khoán Việt Nam", 
                                   time_period: str = "w") -> List[Dict]:
        """
        Search for Vietnamese stock market news
        
        Args:
            query: Search query term
            time_period: Time period (h=hour, d=day, w=week, m=month, y=year)
            
        Returns:
            List of news articles
        """
        # Note: Google News doesn't have a public API, so we're using web scraping
        # This is for demonstration purposes. In production, consider using a proper news API
        
        search_url = f"{self.base_url}/search"
        params = {
            'q': query,
            'hl': 'vi',  # Vietnamese language
            'gl': 'VN',  # Vietnam geo-location
            'ceid': 'VN:vi'  # Vietnam Vietnamese
        }
        
        if time_period:
            params['t'] = time_period
            
        try:
            response = requests.get(search_url, params=params, headers=self.headers)
            response.raise_for_status()
            
            return self._parse_news_results(response.text)
            
        except Exception as e:
            logger.error(f"Error fetching news: {str(e)}")
            return []
    
    def _parse_news_results(self, html_content: str) -> List[Dict]:
        """
        Parse Google News search results from HTML
        
        Args:
            html_content: Raw HTML content from Google News
            
        Returns:
            List of parsed news articles
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        articles = []
        
        # Find news article elements
        # Note: This selector may need to be updated as Google News changes their HTML structure
        news_elements = soup.find_all('article')
        
        for element in news_elements:
            try:
                # Extract title
                title_element = element.find(['h3', 'h4', '[data-n-tid]'])
                title = title_element.get_text().strip() if title_element else "No title"
                
                # Extract link
                link_element = element.find('a', href=True)
                link = link_element['href'] if link_element else ""
                if link.startswith('.'):
                    link = f"{self.base_url}{link[1:]}"
                elif link.startswith('/'):
                    link = f"{self.base_url}{link}"
                
                # Extract source and time
                source_time_element = element.find('time')
                source_time_text = source_time_element.get_text().strip() if source_time_element else ""
                
                # Extract time attribute
                datetime_attr = source_time_element.get('datetime') if source_time_element else None
                
                article = {
                    'title': title,
                    'link': link,
                    'source_time_text': source_time_text,
                    'published_datetime': datetime_attr,
                    'collected_at': datetime.now().isoformat()
                }
                
                articles.append(article)
                
            except Exception as e:
                logger.warning(f"Error parsing article: {str(e)}")
                continue
                
        return articles
    
    def filter_relevant_news(self, articles: List[Dict], keywords: List[str]) -> List[Dict]:
        """
        Filter news articles that are relevant to Vietnamese stock market
        
        Args:
            articles: List of news articles
            keywords: List of keywords to filter by
            
        Returns:
            Filtered list of relevant articles
        """
        filtered_articles = []
        
        for article in articles:
            title = article.get('title', '').lower()
            
            # Check if any keyword is in the title
            if any(keyword.lower() in title for keyword in keywords):
                filtered_articles.append(article)
                
        return filtered_articles

def main():
    """Main function to demonstrate usage"""
    collector = GoogleNewsCollector()
    
    # Search for Vietnamese stock market news from the past week
    print("Searching for Vietnamese stock market news...")
    articles = collector.search_vietnamese_stock_news(
        query="thị trường chứng khoán Việt Nam", 
        time_period="w"
    )
    
    print(f"Found {len(articles)} articles")
    
    # Filter for specific keywords
    relevant_keywords = [
        "VN-Index", "VN30", "HOSE", "chứng khoán", "thị trường",
        "VnDirect", "SSI", "MASAN", "VCB", "FPT"
    ]
    
    filtered_articles = collector.filter_relevant_news(articles, relevant_keywords)
    print(f"Found {len(filtered_articles)} relevant articles")
    
    # Display some results
    for i, article in enumerate(filtered_articles[:5]):
        print(f"\n{i+1}. {article['title']}")
        print(f"   Link: {article['link']}")
        print(f"   Time: {article['source_time_text']}")

if __name__ == "__main__":
    main()