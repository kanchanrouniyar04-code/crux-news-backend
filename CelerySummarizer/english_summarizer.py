from transformers import BartTokenizer, BartForConditionalGeneration
import os
import re
from bs4 import BeautifulSoup
import nltk
from nltk.corpus import stopwords

# from database.db_engine import SessionLocal
# from database.db_models import Summary, Article

"""
ENGLISH SUMMARIZER ONLY FOR CELERY WORKER 
"""

# db = SessionLocal()
nltk.data.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models', 'nltk'))
tokenizer, model = None, None

class EnglishSummarizer:
    def __init__(self):
        local_model_path = os.path.join(os.path.dirname(os. path.abspath(__file__)), '..', 'models',     'bart-large-cnn')
        self.tokenizer = BartTokenizer.from_pretrained(local_model_path)
        self.model = BartForConditionalGeneration.from_pretrained(local_model_path)
        
        
    def chunk_content(self, content, max_length=1024):
        if len(content)<=max_length:
            return [content]
        
        chunks = []
        current_chunk = ""
        words = content.split(" ")
        for word in words:
            if len(current_chunk) + len(word) + 1 > max_length:
                chunks.append(current_chunk)
                current_chunk = word
            else:
                if current_chunk:
                    current_chunk += ' ' + word
                else:
                    current_chunk = word
        
        if current_chunk:
            chunks.append(current_chunk)
        return chunks

    def generate_summary(self, text, max_length=1024):
        inputs = self.tokenizer(text, return_tensors='pt', max_length=max_length, truncation=True, padding='longest')
        summary_ids = self.model.generate(inputs['input_ids'], num_beams=4, max_length=100, early_stopping=True)
        return self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)

    def refined_summary(self, text):
        inputs = self.tokenizer(text, return_tensors='pt', max_length=1024, truncation=True)
        summary_ids = self.model.generate(inputs['input_ids'],num_beams=4, max_length=150)
        refined_summary = self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)
        return refined_summary

    def summarize(self,content):
        chunks = self.chunk_content(content)
        summaries = []
        for chunk in chunks:
            summary = self.generate_summary(chunk)
            summaries.append(summary)
        combined_summary = ' '.join(summaries)
        if len(summaries)>1:
            final_summary = self.generate_summary(combined_summary)
            return self.refined_summary(final_summary)
        return self.refined_summary(combined_summary)
    