import feedparser
import requests

from Fetcher.base_fetcher import BaseFetcher
from Fetcher.ignore_scrape import ignore_link
import config
from database.db_dataclass import ArticleData
from utils.article_hasher import create_article_hash
from utils.html_cleaner import clean_raw_text
from utils.timezone_convertor import get_local_time
from bs4 import BeautifulSoup


class OBRSSFetcher(BaseFetcher):
    def __init__(self, source_id, base_url, source_endpoint, source_name, language):
        super().__init__(source_id, base_url, source_endpoint, source_name, language)
    
    def get_image_from_article(self,entry):
        image_url = None
        response = requests.get(entry.link, headers=self.headers)
        if response.status_code != 200:
            return None
        soup = BeautifulSoup(response.content, 'html.parser')
        image_container = soup.find("div", class_="post_img")
        image = image_container.find("img")["src"]
        image_url = image if image else None

        return image_url
        

    def fetch(self):
        news_article = []
        url = self.url
        try:
            feed = feedparser.parse(url)
            if feed.status != 200:
                return False
            else:
                print("[OurBiratnagar] Scraping..")
                for entry in feed.entries:
                    if ignore_link(entry.link):
                        continue
                    local_time = get_local_time(entry.published)
                    content = entry.content
                    image = self.get_image_from_article(entry)
                    if image is None:
                        image = config.DEFAULT_ARTICLE_IMAGE
                    
                    news_article.append(ArticleData(
                        hash=create_article_hash(self.source_name, entry.title, entry.link),
                        source_id=self.source_id,
                        image=image,
                        title=entry.title,
                        link=entry.link,
                        guid=entry.guid,
                        publish_date=entry.published,
                        local_publish_date=local_time[0],
                        publish_timestamp=local_time[1],
                        content=clean_raw_text(content[0]['value'])
                    ))
                return news_article
        except Exception as e:
            print(f"Error occured {e}")