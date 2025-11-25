import datetime
# from celery import Celery
from celery_app import app
import redis
from SentimentAnalyzer.tasks import generate_summary_sentiment
from database.db_enum import LanguageType
from database.db_models import Summary, Article
from . import settings
from .summarizer_manager import SummarizerManager

from database.db_engine import SessionLocal

"""
CELERY TASK THAT NEEDS TO BE PASSED TO BE WORKER
"""

if settings.REMOTE_REDIS:
    # app = Celery(
    #     'tasks', 
    #     broker=f"redis://:{settings.REDIS_PASSWORD}@{settings.REDIS_IP_ADDRESS}:{settings.REDIS_PORT}/0", 
    #     backend=f"redis://:{settings.REDIS_PASSWORD}@{settings.REDIS_IP_ADDRESS}:{settings.REDIS_PORT}/0"
    # )

    r = redis.Redis(
        host=settings.REDIS_IP_ADDRESS, 
        port=settings.REDIS_PORT, 
        password=settings.REDIS_PASSWORD
    )
else:
    # app = Celery(
    #     'tasks', 
    #     broker=f"redis://{settings.REDIS_IP_ADDRESS}:{settings.REDIS_PORT}/0", 
    #     backend=f"redis://{settings.REDIS_IP_ADDRESS}:{settings.REDIS_PORT}/0"
    # )

    r = redis.Redis(
        host=settings.REDIS_IP_ADDRESS, 
        port=settings.REDIS_PORT
    )


@app.task(queue="summarization")
def summarize_cluster(cluster_id):
    summarizeManager = SummarizerManager()

    db = SessionLocal()
    try:
        articles = db.query(Article).filter(Article.cluster_id==cluster_id).all()
        content = ' '.join([a.content for a in articles])

        language = articles[0].source.language

        summary = summarizeManager.summarize(content, language)

        summary_row = db.query(Summary).filter(Summary.cluster_id==cluster_id).first()
        if summary_row:
            summary_row.summary = summary
            db.commit()
            article_language = db.query(Article).filter(Article.cluster_id==summary_row.cluster_id).first().source.language
            if article_language == LanguageType.ENGLISH:
                r.delete("english_summary_api")
            elif article_language == LanguageType.NEPALI:
                r.delete("nepali_summary_api")
            else:
                pass
            # r.delete(f"summary:{cluster_id}")
            r.srem("summarization_tasks", cluster_id)
            r.delete(f"task_id:{cluster_id}")

            # Sentiment Generation
            generate_summary_sentiment.delay(summary_row.id)
    finally:
        db.close()
