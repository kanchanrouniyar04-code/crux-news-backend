from dataclasses import dataclass
from typing import Optional
from database.db_enum import SentimentSection

@dataclass
class ArticleData:
    hash:str
    source_id:int
    image:str
    title:str
    link:str
    guid:str
    publish_date:str
    local_publish_date:str
    publish_timestamp:float
    content:str
    cluster_id:Optional[str] = None

@dataclass
class SentimentData:
    section: SentimentSection
    predicted:str
    positive_score:float
    neutral_score:float
    negative_score:float

    article_id:Optional[int] = None
    summary_id:Optional[str] = None

    def __post_init__(self):
        if self.section in {SentimentSection.TITLE, SentimentSection.CONTENT}:
            if self.article_id is None:
                raise ValueError(f"`article_id` is required for section={self.section.value}")
            if self.summary_id is not None:
                raise ValueError(f"`summary_id` must be none for section={self.section.value}")
        elif self.section in {SentimentSection.SUMMARY}:
            if self.summary_id is None:
                raise ValueError("`summary_id` is required for section='SUMMARY'")
            if self.article_id is not None:
                raise ValueError("`article_id` must be None for section='SUMMARY'")