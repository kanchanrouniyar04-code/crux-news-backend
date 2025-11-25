from datetime import datetime
import langdetect
import requests
from bs4 import BeautifulSoup
from Fetcher.base_fetcher import BaseFetcher
import config
from database.db_dataclass import ArticleData
from utils.article_hasher import create_article_hash
from utils.devnagri_handler import get_english_date
from utils.html_cleaner import clean_raw_text


class UdghoshFetcher(BaseFetcher):
    def __init__(self, source_id, base_url, source_endpoint, source_name, language):
        super().__init__(source_id, base_url, source_endpoint, source_name, language)

    def udhghosh_article_scraper(self, url):
        response = requests.get(url, headers=self.headers)

        if response.status_code != 200:
            return False
        print(f"[UDGHOSH] Getting article {url}..")

        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.content, "html.parser")
        
        subheading_content = soup.find("b", class_="mb-0 title-below-main")
        subheading = subheading_content.get_text(strip=True) if subheading_content else ""
        content = soup.find("div", class_="text-dark h5 lh-base text-main-justify detail-main-style text-justify").get_text(separator='\n', strip=True)
        
        return str(subheading+content)


    def fetch(self):
        url = self.url
        articles_list = []
    
        response = requests.get(url, headers=self.headers)
        # print(response.status_code)
        if response.status_code != 200:
            return False
        print(f"[UDGHOSH] Scraping..")

        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.content, 'html.parser')

        # page headline
        headline = soup.find("div", class_="container-fluid py-5 px-md-5 bg-light wow fadeInUp")
        article_link = headline.find("a", class_="container-fluid")["href"]
        img = headline.find("img", class_="img-fluid")
        img = str(self.base_url + img['src']) if img else None
        headline_title = headline.find("h1", class_="mb-0 text-dark fw-bolder lh-base").text
        date_published = headline.find("small").get_text(strip=True)
        english_date_published = get_english_date(date_published)

        content = self.udhghosh_article_scraper(article_link)

        if content == False:
            print(f"Unable to scrape article {article_link}")
            return False
        else:
            article_content = content
        dt = datetime.strptime(str(english_date_published), "%Y-%m-%d")

        if img is None:
            img = config.DEFAULT_ARTICLE_IMAGE

        articles_list.append(ArticleData(
            hash=create_article_hash(self.source_name, headline_title, article_link),
            source_id=self.source_id,
            image=img,
            title=headline_title,
            link=article_link,
            guid=article_link,
            publish_date=str(english_date_published),
            local_publish_date=str(english_date_published),
            publish_timestamp=dt.timestamp(),
            content=clean_raw_text(article_content)
        ))
        


        # other articles
        articles_container = soup.find("div", class_="container-fluid py-5 px-md-5 wow fadeInUp")
        articles = articles_container.find_all("div", class_="col-lg-4 mb-2 text-center")
        for article in articles:
            article_link = article.find("a")["href"]
            img = article.find("img", class_="w-100 img-fluid img-cat-news-list rounded wow zoomIn")
            img = str(self.base_url + img['src']) if img else None
            headline_title = article.find("h5", class_="mb-0 text-dark fw-bolder").get_text(strip=True)
            date_published = article.find("small").get_text(strip=True)
            english_date_published = get_english_date(date_published)

            content = self.udhghosh_article_scraper(article_link)
            if content == False:
                print(f"Unable to scrape article {article_link}")
                return False
            else:
                article_content = content

            dt = datetime.strptime(str(english_date_published), "%Y-%m-%d")

            if img is None:
                img = config.DEFAULT_ARTICLE_IMAGE
            
            articles_list.append(ArticleData(
                hash=create_article_hash(self.source_name, headline_title, article_link),
                source_id=self.source_id,
                image=img,
                title=headline_title,
                link=article_link,
                guid=article_link,
                publish_date=str(english_date_published),
                local_publish_date=str(english_date_published),
                publish_timestamp=dt.timestamp(),
                content=clean_raw_text(article_content)
            ))

        return articles_list

