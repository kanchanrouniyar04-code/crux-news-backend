import os
from transformers import MT5ForConditionalGeneration, MT5Tokenizer
from bs4 import BeautifulSoup
import torch

class NepaliSummarizer:
    def __init__(self):
        local_model_path = os.path.join(os.path.dirname(os. path.abspath(__file__)), '..', 'models',     'mt5_nepali_model')
        self.tokenizer = MT5Tokenizer.from_pretrained("./models/mt5_nepali_model")
        self.model = MT5ForConditionalGeneration.from_pretrained(local_model_path)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
    
    def summarize(self,text):
        """
        Summarizes the given Nepali text using the loaded MT5 model.

        Args:
            text (str): The input text in Nepali, potentially containing HTML.

        Returns:
            str: The summarized text.
        """

        input_ids = self.tokenizer.encode(
            text,
            return_tensors="pt",
            max_length=1024,
            truncation=True,
            padding='longest'
        ).to(self.device) 

        summary_ids = self.model.generate(
            input_ids,
            max_length=256,
            min_length=150,
            do_sample=True,
            top_k=50,
            top_p=0.95,
            no_repeat_ngram_size=3,
            repetition_penalty=1.2,
            length_penalty=1.5,
            num_beams=4,
            early_stopping=True
        )

        # Decode the summary IDs back to text
        return self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)

            