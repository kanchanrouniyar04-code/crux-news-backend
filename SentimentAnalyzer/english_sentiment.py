from scipy.special import softmax
from SentimentAnalyzer.sentiment_baseclass import SentimentBaseClass
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import numpy as np

class EnglishSentiment(SentimentBaseClass):
    def __init__(self):
        self.model_dir = "./models/twitter_roberta_sentiment"
        self.tokenizer = None
        self.model = None
        super().__init__()
    
    def english_chunk_text(self, text, max_len=450, overlap=50):
        """
        Chunks large english text
        """
        tokens = self.tokenizer.encode(text, add_special_tokens=False)
        chunks = []
        start = 0
        while start < len(tokens):
            end = min(start + max_len, len(tokens))
            chunk = self.tokenizer.decode(tokens[start:end], skip_special_tokens=True)
            chunks.append(chunk)
            start += max_len - overlap
        return chunks


    def english_analyze_sentiment(self, text):
        """
        Uses model to analyze sentiment of provided text
        """
        encoded_input = self.tokenizer(text, return_tensors='pt', truncation=True, max_length=512)
        output = self.model(**encoded_input)
        scores = output.logits[0].detach().numpy()
        scores = softmax(scores)  # Turn logits into probabilities
        
        labels = ['Negative', 'Neutral', 'Positive']
        
        # Create a dictionary of label -> score
        sentiment_scores = {labels[i]: float(scores[i]) for i in range(len(labels))}
        return sentiment_scores

    def analyze(self, text):
        """
        Takes entire text and then chunks them. Sentiment of each chunk are analyzed and finally mean of entire chunk sentiment is returned as result.\n
        {
            "positive": 0.12,
            "neutral": 0.78,
            "negative": 0.10,
            "predicted": "Neutral"
        }
        """

        if self.tokenizer is None:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_dir)
        if self.model is None:
            self.model = AutoModelForSequenceClassification.from_pretrained(self.model_dir)


        chunks = self.english_chunk_text(text)
        results = []
        for chunk in chunks:
            scores = self.english_analyze_sentiment(chunk)
            # print(scores)
            results.append(scores)
        
        # print(results)
        avg_negative = np.mean([r['Negative'] for r in results])
        avg_neutral = np.mean([r['Neutral'] for r in results])
        avg_positive = np.mean([r['Positive'] for r in results])

        if avg_positive > avg_negative and avg_positive > avg_neutral:
            predicted = "Positive"
        elif avg_negative > avg_positive and avg_negative > avg_neutral:
            predicted = "Negative"
        else:
            predicted = "Neutral"

        preds = self.numpy_to_percentage(avg_negative, avg_neutral, avg_positive)
        return {
            "avg_scores": {"Negative": preds['negative'], "Neutral":preds['neutral'] ,"Positive": preds['positive']},
            "predicted": predicted
        }