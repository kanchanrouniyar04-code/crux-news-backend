import traceback
from SentimentAnalyzer.english_sentiment import EnglishSentiment
from SentimentAnalyzer.nepali_sentiment import NepaliSentiment
from database.db_engine import SessionLocal
from database.db_enum import LanguageType, SentimentSection
from database.db_models import Article, Sentiment, Source, Summary
from sqlalchemy.orm import aliased

class SentimentManager:
    def __init__(self):
        print("[TRACE] SentimentManager.__init__ called from:\n", "".join(traceback.format_stack()))
        print("[SentimentManager] Initializing")

        print("Step 1: Creating EnglishSentiment...")
        self.english = EnglishSentiment()
        print("Step 2: Creating NepaliSentiment...")
        self.nepali = NepaliSentiment()
        print("Step 3: Creating DB session...")
        self.db = SessionLocal()
        print("[SentimentManager] Done Initializing")

    def get_sentiment_for_previous_articles(self):
        """
        Generates sentiment for articles that missed sentiment analysis previously
        """
        SentimentAlias = aliased(Sentiment)
        
        articles = (
            self.db.query(Article)
            .join(Source, Article.source_id == Source.id)
            .outerjoin(SentimentAlias, Article.id == SentimentAlias.article_id)
            .filter(SentimentAlias.article_id == None)
            .all()
        )

        print(f"[INFO] Found {len(articles)} articles without sentiment.")
        if not articles:
            print("[INFO] No articles to process for sentiment.")
        else:
            for article in articles:
                print(f"[INFO] Generating sentiment for article ID: {article.id}")
                self.generate_article_sentiment(article.id)
                
        summaries = (
            self.db.query(Summary)
            .join(Article, Summary.cluster_id == Article.cluster_id)
            .join(Source, Article.source_id == Source.id)
            .outerjoin(SentimentAlias, Summary.id == SentimentAlias.summary_id)
            .filter(SentimentAlias.summary_id == None)
            .all()
        )

        print(f"[INFO] Found {len(summaries)} summaries without sentiment.")
        if not summaries:
            print("[INFO] No summaries to process for sentiment.")
        else:
            for summary in summaries:
                print(f"[INFO] Generating sentiment for summary ID: {summary.id}")
                self.get_summary_sentiment(summary.id)

        print("[INFO] Sentiment processing complete.")
    
    def generate_article_sentiment(self, article_id):
        """
        Generates sentiment for title, content for new article
        """
        print(f"[SentimentManager]Generating sentiment for article {article_id}")
        article = self.db.query(Article).filter(Article.id==article_id).first()
        # sentiment = self.db.query(Sentiment).filter(Sentiment.article_id==article_id).all()
        if article is None:
            print("[SentimentManager]No such article exists!")
            return None
        if len(article.sentiments) == 0:
            if article.source.language==LanguageType.ENGLISH:
                # print(article.title)
                title = self.english.analyze(article.title)
                text = self.english.analyze(article.content)

                self.english.save(title, SentimentSection.TITLE, article_id=article.id)
                self.english.save(text, SentimentSection.CONTENT, article_id=article.id)
            elif article.source.language==LanguageType.NEPALI:
                title = self.nepali.analyze(article.title)
                text = self.nepali.analyze(article.content)

                self.nepali.save(title, SentimentSection.TITLE, article_id=article.id)
                self.nepali.save(text, SentimentSection.CONTENT, article_id=article.id)
            else:
                raise ValueError("Unsupported language!")
        elif len(article.sentiments) == 1:
            if article.sentiments[0].section == SentimentSection.TITLE:
                print(f"Title exists for Article {article.title}")
                if article.source.language==LanguageType.ENGLISH:
                    text = self.english.analyze(article.content)
                    self.english.save(text, SentimentSection.CONTENT, article_id=article.id)
                elif article.source.language==LanguageType.NEPALI:
                    text = self.nepali.analyze(article.content)
                    self.nepali.save(text, SentimentSection.CONTENT, article_id=article.id)
                else:
                    raise ValueError("Unsupported language!")

            elif article.sentiments[0].section == SentimentSection.CONTENT:
                print(f"Content exists for Article {article.title}")
                if article.source.language==LanguageType.ENGLISH:
                    title = self.english.analyze(article.title)
                    self.english.save(title, SentimentSection.TITLE, article_id=article.id)
                elif article.source.language==LanguageType.NEPALI:
                    title = self.nepali.analyze(article.title)
                    self.nepali.save(title, SentimentSection.TITLE, article_id=article.id)
                else:
                    raise ValueError("Unsupported language!")
            
            else:
                pass

        else:
            # Already Exists
            print(f"Already exists for Article {article.title}")

    
    def get_summary_sentiment(self, summary_id):
        """
        Generate sentiment for summary after queued summary is complete
        """

        summary = self.db.query(Summary).filter(Summary.id==summary_id).first()
        if summary is None:
            print(f"No summary for id {summary.id}")
            return None
        if summary.summary is None:
            print(f"Summary for id {summary.id} not yet created!")
            return None
        
        if summary.article.source.language == LanguageType.ENGLISH:
            summary_sentiment = self.english.analyze(summary.summary)

            self.english.save(summary_sentiment, SentimentSection.SUMMARY, summary_id=summary.id)
        elif summary.article.source.language == LanguageType.NEPALI:
            summary_sentiment = self.nepali.analyze(summary.summary)

            self.nepali.save(summary_sentiment, SentimentSection.SUMMARY, summary_id=summary.id)
        
