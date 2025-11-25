from typing import List

import urllib
import urllib.parse
from database.db_dataclass import ArticleData

class BaseFetcher:
    def __init__(self, source_id:str, base_url:str, source_endpoint:str, source_name:str, language:str):
        # print(source_endpoint)
        self.source_id = source_id
        self.base_url = base_url
        self.source_endpoint = source_endpoint.strip()
        self.url = urllib.parse.urljoin(self.base_url,self.source_endpoint)
        self.source_name = source_name
        self.language = language
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8', # Explicitly accept HTML
            'Accept-Language': 'en-US,en;q=0.5', # Optional: specify language
            'DNT': '1', # Do Not Track Request Header
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }

    def fetch(self) -> List[ArticleData]:
        """
        Returns a list of ArticleData objects.
        """

        raise NotImplementedError("Fetch must be implemented by subclasses")
