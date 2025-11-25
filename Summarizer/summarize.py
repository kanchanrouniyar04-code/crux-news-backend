from database.db_engine import SessionLocal
from database.db_models import Summary, Article


db = SessionLocal()

def init_summary_db():
    articles = db.query(Article).all()
    
    clusters_id = []
    for article in articles:
        if article.cluster_id == None:
            continue
        if article.cluster_id in clusters_id:
            continue
        else:
            clusters_id.append(article.cluster_id)
    # print(len(clusters_id))
    for _id in clusters_id:
        summaries = db.query(Summary).filter(Summary.cluster_id == _id).first()
        if summaries is None:
            summaries = Summary(
                cluster_id = _id
            )
            db.add(summaries)
            db.commit()
    db.close()
