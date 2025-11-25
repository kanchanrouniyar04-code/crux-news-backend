import urllib.parse
import feedparser
import newspaper
from Fetcher.base_fetcher import BaseFetcher
from Fetcher.ignore_scrape import ignore_link

import config
from database.db_dataclass import ArticleData
from utils.article_hasher import create_article_hash
from utils.html_cleaner import clean_raw_text
from utils.timezone_convertor import get_local_time



class BBCRSSFetcher(BaseFetcher):
    def __init__(self, source_id, base_url, source_endpoint, source_name, language):
        super().__init__(source_id, base_url, source_endpoint, source_name, language)

    def get_article_with_newspaper(self,entry):
        print(f"[BBC] Getting article {entry.link}")
        article = newspaper.article(entry.link)
        if article.top_image:
            image = article.top_image
        return image, article.text
    
    def get_image_from_article(self,entry):
        image_url = None

        if 'enclosures' in entry and len(entry.enclosures) > 0:
            for enclosure in entry.enclosures:
                if enclosure.type.startswith('image/'):  # Check if it's an image
                    image_url = enclosure.href
                    break

        if not image_url and 'media_content' in entry:
            for media in entry.media_content:
                if 'url' in media:
                    image_url = media['url']
                    break

        if not image_url and 'image' in entry:
            image_url = entry.image

        if image_url:
            return image_url
        else:
            return None

    def fetch(self):
        news_article = []
        url = self.url
        try:
            feed = feedparser.parse(url)
            if feed.status != 200:
                return False
            else:
                print("[BBC] Scraping..")
                for entry in feed.entries:
                    if ignore_link(entry.link):
                        continue
                    local_time = get_local_time(entry.published)
                    if not 'content' in entry:
                        image, content = self.get_article_with_newspaper(entry)
                    else:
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
                        content=clean_raw_text(content)
                    ))
                    # print(entry)
                return news_article
        except Exception as e:
            print(f"Error occured {e}")

