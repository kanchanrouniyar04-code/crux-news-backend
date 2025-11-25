from dataclasses import asdict
import os
import config
from database.db_engine import SessionLocal
from database.db_models import Article, Source
from database.db_dataclass import ArticleData
from typing import List
import json

from utils.file_handler import image_upload
from utils.server_image import upload_image_to_server
from SentimentAnalyzer.SentimentManager import SentimentManager


def saveArticle(data:List[ArticleData]):
    try:
        db = SessionLocal()
        articles_dict_list = [asdict(article) for article in data]
        source_name = db.query(Source).filter(Source.id==articles_dict_list[0]['source_id']).first().name
        print(f"Saving articles from {source_name}")
        for article in articles_dict_list:
            article_exists = db.query(Article).filter(Article.hash==article['hash']).first()
            if not article_exists:
                if article['image'] != config.DEFAULT_ARTICLE_IMAGE:
                    print(f"[DEBUG] Uploading image: {article['image']}")
                    img = image_upload(article['image'], config.ARTICLE_IMAGE_UPLOAD_PATH, os.getcwd(), thumbnail=False)
                    print(f"[DEBUG] Uploaded image to local: {img}")
                    
                    if config.REMOTE_HOST:
                        local_file = os.path.join(os.path.abspath(__file__), '..', '..', img)
                        local_file = os.path.abspath(local_file)
                        print(f"[DEBUG] Local file resolved to: {local_file}")
                        
                        if os.path.exists(local_file):
                            print(f"[DEBUG] File exists. Attempting remote upload...")
                            upload_image_to_server(local_file, config.REMOTE_IMAGE_UPLOAD, config.UPLOAD_MEDIA_SECRET_KEY)
                            print(f"[DEBUG] Remote upload complete.")
                        else:
                            print("[WARN] File does not exist, skipping remote upload.")
                else:
                    img = article['image']
                
                new_article = Article(
                    hash = article['hash'],
                    source_id = article['source_id'],
                    image = img,
                    title = article['title'],
                    link = article['link'],
                    guid = article['guid'],
                    publish_date = article['publish_date'],
                    local_publish_date = article['local_publish_date'],
                    publish_timestamp = article['publish_timestamp'],
                    content = article['content']
                )

                db.add(new_article)
                db.commit()

                # SENTIMENT ANALYSIS
                print("[Sentiment analyser] Generating sentiment for downloaded article.")
                try:
                    sentimentManager = SentimentManager()
                    print("[DEBUG] SentimentManager initialized.")
                    saved_new_article = db.query(Article).filter(Article.hash==article['hash']).first()
                    
                    sentimentManager.generate_article_sentiment(saved_new_article.id)
                    print("[INFO] Sentiment manager completed")
                except Exception as e:
                    print("[ERROR] Exception in get_sentiment_for_previous_articles:", e)
                finally:
                    del sentimentManager
                    db.close()

            else:
                print("Article exists!")
    finally:
        db.close()