import threading
from Fetcher.fetcher_registry import load_fetcher_instances
from database.db_models import Source
from database.db_engine import SessionLocal
from Fetcher.saveArticle import saveArticle

def article_fetcher(source):
    try:
        fetcher = load_fetcher_instances(source.scraper_key, source.id,source.base_url, source.endpoint, source.name, source.language)
        # print(fetcher)
        articles = fetcher.fetch()
        saveArticle(articles)


    except Exception as e:
        print(f"Error occured {e}")

def run_fetcher():
    try:
        db = SessionLocal()
        sources = db.query(Source).filter(Source.is_active==True).all()
        threads = []
        for source in sources:
            t = threading.Thread(target=article_fetcher, args=(source,))
            t.start()
            threads.append(t)
            
        for thread in threads:
            thread.join()   

    except Exception as e:
        print(f"Error occured {e}")

    finally:
        db.close()

"""
scrape on the basis of ttl
"""
