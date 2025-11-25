# Crux - News Summarizer Backend
![System Architecture](images/systemarchitecture.drawio.png)
```bash
> python --version
  Python 3.10.0
```
Setup your virtual environment and then install requirements.

```
pip install -r requirements.txt
```

Also install Redis.

## Models Used (Inside `models/` folder)

- [`facebook/bart-large-cnn`](https://huggingface.co/facebook/bart-large-cnn) — for english summarization
- `nltk` — for basic natural language processing
- [`paraphrase-MiniLM-L3-v2`](https://huggingface.co/sentence-transformers/paraphrase-MiniLM-L3-v2) — for clustering semantic similarity
- [`GenzNepal/mt5-summarize-nepali`](https://huggingface.co/GenzNepal/mt5-summarize-nepali) — for nepali article summarization
- [`cardiffnlp/twitter-roberta-base-sentiment`](https://huggingface.co/cardiffnlp/twitter-roberta-base-sentiment) — for english article sentiment
- Custom model fine tuned with [`Nepali Dataset by SamirWagle`](https://www.kaggle.com/datasets/sameerwagle/sentimentanalysisnepalidataset?resource=download&select=final_preprocessed_012.csv) on [`google-bert/bert-base-multilingual-cased`](https://huggingface.co/google-bert/bert-base-multilingual-cased)
---
## Setup ```.env```  file
```
DATABASE_USERNAME = "YOUR-DB-USERNAME"
DATABASE_PASSWORD = "YOUR-DB-PASSWORD"
DATABASE_HOSTNAME = "YOUR-DB-HOST-IP"
DATABASE_NAME = "YOUR-DB-NAME"

JWT_SECRET_KEY = "SECRET-KEY-FOR-JWT-ACCESS-TOKEN"
JWT_REFRESH_SECRET_KEY = "SECRET-KEY-FOR-JWT-REFRESH-TOKEN"

ADMIN_JWT_SECRET_KEY = "ADMIN_JWT_ACCESS_TOKEN_SECRET_KEY"
ADMIN_JWT_REFRESH_SECRET_KEY = "ADMIN_JWT_ACCESS_REFRESH_SECRET_KEY"
FLASK_SECRET_KEY = "FLASK-SECRET-KEY"

LOCAL_REDIS_IP_ADDRESS = "localhost"
LOCAL_REDIS_PORT = 6379 #change if something else
LOCAL_REDIS_PASSWORD = ""

GLOBAL_REDIS_IP_ADDRESS = "REMOTE-REDIS-IP-IF-USING-REMOTE-HOST"
GLOBAL_REDIS_PORT = 6379 #check port
GLOBAL_REDIS_PASSWORD = "REMOTE-REDIS-PASSWORD"

UPLOAD_MEDIA_SECRET_KEY = "SOME-SECRET-KEY-FOR-UPLOAD"

REMOTE_URL = "REMOTE_IP:PORT/upload/"

GMAIL_SMTP_USER = ""
GMAIL_APP_PASSWORD = ""
SMTP_SECRET_KEY = ""
SMTP_SALT = ""
```


## Media Storage

- **Article images** are saved inside:
  ```
  media/img/article/
  ```

- **Source logo images** are saved inside:
  ```
  media/img/source_logo/
  ```


---
## Running API
In a separate terminal, start the FastAPI. By default you can access api at ```localhost:800/```  

```bash
python main.py
``` 


Make sure redis-server is running as we use caching for ```/api/```.

---

## Running Admin
In a separate terminal, start the Fastapi. By default you can access admin panel at ```localhost:5000/admin```  
```bash
python run_admin.py
```
---
## Adding a news source fetcher
In admin we have option to add source but we must have fetcher assigned to each source as they may be in different format. Some may be RSS and for some we may need to scrape the website. So we create a custom fetcher class and inherit BaseFetcher for it and write `fetch()` logic that returns a list of articles. We then link that inside `fetcher_config.yaml` file like shown below. Now our fetcher gets displayed to admin for source and is able to assign them while running `article_pipeline.py`.
```bash
BBCRSSFetcher:
 module: Fetcher.custom_rss.bbc 
 class: BBCRSSFetcher
```
---

## Running Article Pipeline
In a separate terminal, start the article pipeline. It scrapes active news sources, clusters them, initializes summary database and adds unsummarized articles to queue for celery worker to process  
```bash
python article_pipeline.py
```
---

## Running Celery flower
To visualize the workers and tasks we can use celery flower. By default you can access  at ```localhost:5555/```  
```bash
celery -A celery_app flower
```

Make sure Redis is running before launching.

---

## Running Celery Workers
In a separate terminal, start the Celery worker to process queued summarization tasks:

```bash
celery -A celery_app worker -Q summarization -l info --pool=solo
```
In a separate terminal, start the Celery worker to process queued sentiment tasks:

```bash
celery -A celery_app worker -Q sentiment -l info --pool=solo
```

In a separate terminal, start the Celery worker to send email verification link:

```bash
celery -A utils.verify_mail worker -l info --pool=solo
```

Make sure Redis is running before launching the worker.

---

## Future Improvements
- Dockerize the app for easier deployment
- Add automatic retriggering pipelines via Celery Beat
- Websocket support for real-time updates to users
- Admin approval workflows for generated summaries

---


## Acknowledgements
- [FastAPI](https://fastapi.tiangolo.com/)
- [Flask-Admin](https://flask-admin.readthedocs.io/)
- [Redis](https://redis.io/)
- [Celery](https://docs.celeryq.dev/)
- [Huggingface Transformers](https://huggingface.co/transformers/)
- [NLTK](https://www.nltk.org/)
- [Sentiment Analysis Nepali Dataset by SamirWagle](https://www.kaggle.com/datasets/sameerwagle/sentimentanalysisnepalidataset?resource=download&select=final_preprocessed_012.csv)
---
