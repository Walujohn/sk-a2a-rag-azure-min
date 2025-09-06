import os
from typing import List, Dict
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient

AZ_SEARCH_ENDPOINT = os.getenv("AZ_SEARCH_ENDPOINT")
AZ_SEARCH_INDEX    = os.getenv("AZ_SEARCH_INDEX")
AZ_SEARCH_KEY      = os.getenv("AZ_SEARCH_KEY")

class AiSearch:
    def __init__(self):
        if not all([AZ_SEARCH_ENDPOINT, AZ_SEARCH_INDEX, AZ_SEARCH_KEY]):
            raise RuntimeError("Azure AI Search env vars missing")
        cred = AzureKeyCredential(AZ_SEARCH_KEY)
        self.client = SearchClient(AZ_SEARCH_ENDPOINT, AZ_SEARCH_INDEX, cred)

    def search(self, query: str, top: int = 5) -> List[Dict]:
        results = self.client.search(search_text=query, top=top)
        out = []
        for r in results:
            out.append({
                "id": r.get("id") or r.get("key") or "",
                "title": r.get("title") or r.get("metadata_title") or "Untitled",
                "content": r.get("content") or r.get("chunk") or "",
                "source": r.get("source") or r.get("url") or "",
                "score": getattr(r, "@search.score", 0.0),
            })
        return out
