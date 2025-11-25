# from celery import Celery
from celery_app import app
import config
from SentimentAnalyzer.SentimentManager import SentimentManager


# if config.REMOTE_HOST:
#     app = Celery(
#         'tasks', 
#         broker=f"redis://:{config.SUMMARY_REDIS_PASSWORD}@{config.SUMMARY_REDIS_IP_ADDRESS}:{config.SUMMARY_REDIS_PORT}/0"
#     )
# else:
#     app = Celery(
#         'tasks', 
#         broker=f"redis://{config.SUMMARY_REDIS_IP_ADDRESS}:{config.SUMMARY_REDIS_PORT}/0"
#     )

@app.task(queue="sentiment")
def generate_summary_sentiment(summary_id):
    print(f"[Sentiment analyser] Generating sentiment for summary {summary_id}.")
    try:
        sentimentManager = SentimentManager()
        print("[DEBUG] SentimentManager initialized.")
        sentimentManager.get_summary_sentiment(summary_id=summary_id)
        print("[INFO] Sentiment manager completed")
    except Exception as e:
        print(f"Some error in queued summary sentiment generation occured:  {e} ")
    finally:
        del sentimentManager
