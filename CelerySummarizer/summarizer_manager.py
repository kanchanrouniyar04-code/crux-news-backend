from database.db_enum import LanguageType
from .english_summarizer import EnglishSummarizer
from .nepali_summarizer import NepaliSummarizer

class SummarizerManager:
    def __init__(self):
        self.english = None
        self.nepali = None

    def summarize(self, text:str, lang:str) -> str:
        if lang == LanguageType.ENGLISH:
            if self.english is None:
                self.english = EnglishSummarizer()
            return self.english.summarize(text)
        elif lang == LanguageType.NEPALI:
            if self.nepali is None:
                self.nepali = NepaliSummarizer()
            return self.nepali.summarize(text)
        else:
            raise ValueError(f"Unsupported language: {lang}")
        