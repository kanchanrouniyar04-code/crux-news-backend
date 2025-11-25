from celery import Celery
import config

if config.REMOTE_HOST:
    app = Celery(
        'tasks', 
        broker=f"redis://:{config.SUMMARY_REDIS_PASSWORD}@{config.SUMMARY_REDIS_IP_ADDRESS}:{config.SUMMARY_REDIS_PORT}/0", 
        backend=f"redis://:{config.SUMMARY_REDIS_PASSWORD}@{config.SUMMARY_REDIS_IP_ADDRESS}:{config.SUMMARY_REDIS_PORT}/0"
    )
else:
    app = Celery(
        'tasks', 
        broker=f"redis://{config.SUMMARY_REDIS_IP_ADDRESS}:{config.SUMMARY_REDIS_PORT}/0", 
        backend=f"redis://{config.SUMMARY_REDIS_IP_ADDRESS}:{config.SUMMARY_REDIS_PORT}/0"
    )

app.conf.include = ['CelerySummarizer.tasks', 'SentimentAnalyzer.tasks']

# app.autodiscover_tasks([
#     'CelerySummarizer.tasks',
#     'SentimentAnalyzer.tasks'
# ])
