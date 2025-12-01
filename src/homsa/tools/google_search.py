import os
import requests
from typing import List, Dict, Optional

class GoogleSearchTool:
    """
    Lightweight wrapper around Google Custom Search API.
    Requires env vars:
      - GOOGLE_CUSTOM_SEARCH_API_KEY
      - GOOGLE_CUSTOM_SEARCH_CX
    """
    def __init__(self, api_key: Optional[str] = None, cx: Optional[str] = None):
        self.api_key = api_key or os.getenv("GOOGLE_CUSTOM_SEARCH_API_KEY")
        self.cx = cx or os.getenv("GOOGLE_CUSTOM_SEARCH_CX")

    def is_configured(self) -> bool:
        return bool(self.api_key and self.cx)

    def search(self, query: str, num: int = 5) -> List[Dict]:
        if not self.is_configured():
            return []
        url = "https://www.googleapis.com/customsearch/v1"
        params = {
            "key": self.api_key,
            "cx": self.cx,
            "q": query,
            "num": max(1, min(num, 10)),
        }
        try:
            resp = requests.get(url, params=params, timeout=10)
            resp.raise_for_status()
            items = resp.json().get("items", [])
            results = []
            for i in items:
                results.append({
                    "title": i.get("title"),
                    "link": i.get("link"),
                    "snippet": i.get("snippet", ""),
                    "displayLink": i.get("displayLink", ""),
                })
            return results
        except Exception:
            return []
