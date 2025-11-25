import numpy as np
from scipy.special import softmax
import torch
from SentimentAnalyzer.sentiment_baseclass import SentimentBaseClass
from nepalikit.tokenization import Tokenizer
from transformers import AutoModelForSequenceClassification, AutoTokenizer

class NepaliSentiment(SentimentBaseClass):
    def __init__(self):
        print("[NepaliSentiment] Initializing...")
        self.model_dir = "./models/mb-bert-nepali-sentiment-102k"
        self.np_tokenizer = Tokenizer()
        print("[NepaliSentiment] Nepali Tokenizer loaded.")
        self.model = None
        self.tokenizer = None
        super().__init__()
    
    def analyze_sentiment(self, text):
        """
        Analyzes sentiment of provided text
        """
        inputs = self.tokenizer(text, return_tensors="pt", truncation=True, max_length=256)
        with torch.no_grad():
            outputs = self.model(**inputs)
        logits = outputs.logits[0].detach().numpy()
        scores = softmax(logits)
        
        # Adjust label list according to number of output classes
        labels = ["Negative", "Neutral", "Positive"]  # Only 2 classes
        sentiment_scores = {labels[i]: float(scores[i]) for i in range(len(scores))}
        
        predicted_label = labels[int(scores.argmax())]
        
        return {
            "scores": sentiment_scores,
            "predicted": predicted_label
        }

    def break_sentence(self, sentence, model_len, overlap=20):
        """
        Breaks large sentence into multiple sub sentences for analyzing
        """
        max_len=model_len-22
        tokens = self.tokenizer.tokenize(sentence)
        start = 0
        broken_sentences = []

        while start < len(tokens):
            end = start + max_len
            chunk_tokens = tokens[start:end]
            chunk_ids = self.tokenizer.convert_tokens_to_ids(chunk_tokens)
            decoded_chunk = self.tokenizer.decode(chunk_ids, clean_up_tokenization_spaces=True)
            broken_sentences.append(decoded_chunk)
            start += max_len - overlap

        return broken_sentences
    
    def analyze(self, text, max_len=256):
        
        if self.model is None:
            self.model = AutoModelForSequenceClassification.from_pretrained(self.model_dir)
            print("[NepaliSentiment] Model loaded.")    
        if self.tokenizer is None:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_dir)
            print("[NepaliSentiment] Tokenier loaded.")

        results = []
        sentences = self.np_tokenizer.tokenize(text, level="sentence")  # Sentence-level

        for i, sentence in enumerate(sentences):
            sent_len = len(self.tokenizer.tokenize(sentence))
            if sent_len > max_len:
                # get_overlapped_chunked_sentence(article, sentence, i, sent_len)
                # print(f"breaking sentence {sentence} of length {sent_len}")
                for sentence_chunk in self.break_sentence(sentence, max_len):
                    sent_chunk_len = len(self.tokenizer.tokenize(sentence_chunk))
                    # print(f"analyzing {sentence_chunk} of length {sent_chunk_len}")
                    if sentence_chunk == "":
                        continue
                    result = self.analyze_sentiment(sentence)
                    results.append(result["scores"])
                # print("\n\n")

            if sentence == "":
                continue
            # print(f"Done for chunk {i+1} os fize {sent_len}")
            result = self.analyze_sentiment(sentence)
            results.append(result["scores"])
        
        avg_negative = np.mean([r["Negative"] for r in results])
        avg_neutral = np.mean([r["Neutral"] for r in results])
        avg_positive = np.mean([r["Positive"] for r in results])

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
    


    

    