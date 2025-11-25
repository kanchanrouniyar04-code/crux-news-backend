from typing import Dict
from database.db_enum import SentimentSection
from database.db_dataclass import SentimentData
from database.db_engine import SessionLocal
from database.db_models import Sentiment

class SentimentBaseClass:
    def __init__(self):
        self.db = SessionLocal()
        self.tokenizer = None
        self.model = None
    
    def numpy_to_percentage(self, negative, neutral, positive):
        n = [negative, neutral, positive]
        percentage_array = n * 100
        percentage_str = [f'{x:.2f}' for x in percentage_array]
        return {
            "negative":percentage_str[0],
            "neutral":percentage_str[1],
            "positive":percentage_str[2]
        }

    def analyze(self, text:str, section:SentimentSection) -> Dict[str, str]:
        """
        Returns Sentiment analysis as
        {
            "positive": 0.12,
            "neutral": 0.78,
            "negative": 0.10,
            "predicted": "Neutral"
        }
        """

        raise NotImplementedError("analyze must be implemented by subclassed")
    
    def save(self, result:dict, section:SentimentSection, article_id=None, summary_id=None):
        if article_id:
            check_sentiment = self.db.query(Sentiment).filter(Sentiment.article_id==article_id).all()
            if len(check_sentiment) >= 2:
                print(f"Sentiment for Article id {article_id} already exists")
                return None
        elif summary_id:
            check_sentiment = self.db.query(Sentiment).filter(Sentiment.summary_id==summary_id).all()
            if len(check_sentiment) >= 1:
                print(f"Sentiment for Summary {summary_id} already exists")
                return None
        else:
            print("[Setiment save] Some Unknown error")
            return None
        sentiment = Sentiment(
            section=section,
            predicted=result["predicted"],
            positive_score=result["avg_scores"]["Positive"],
            negative_score=result["avg_scores"]["Negative"],
            neutral_score=result["avg_scores"]["Neutral"],
            article_id=article_id,
            summary_id=summary_id
        )
    
        self.db.add(sentiment)
        self.db.commit()
        return sentiment
