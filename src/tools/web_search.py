import os
import requests
from typing import List
from ..schemas import SearchResult, SearchResults

BING_KEY = os.getenv("BING_SEARCH_KEY")
SERPAPI_KEY = os.getenv("SERPAPI_KEY")

def web_search(query: str, top_k: int = 5) -> SearchResults:
    if BING_KEY:
        r = requests.get(
            "https://api.bing.microsoft.com/v7.0/search",
            headers={"Ocp-Apim-Subscription-Key": BING_KEY},
            params={"q": query, "count": top_k, "textDecorations": False},
            timeout=20,
        )
        r.raise_for_status()
        items = r.json().get("webPages", {}).get("value", [])
        results = [SearchResult(title=i["name"], url=i["url"], snippet=i.get("snippet","")) for i in items]
        return SearchResults(query=query, results=results, source="bing")

    if SERPAPI_KEY:
        r = requests.get(
            "https://serpapi.com/search.json",
            params={"q": query, "api_key": SERPAPI_KEY},
            timeout=20,
        )
        r.raise_for_status()
        organic = r.json().get("organic_results", [])[:top_k]
        results = [SearchResult(title=i.get("title",""), url=i["link"], snippet=i.get("snippet","")) for i in organic]
        return SearchResults(query=query, results=results, source="serpapi")

    # Offline stub (so tests don’t fail with no keys)
    return SearchResults(query=query, results=[
        SearchResult(title="(offline) RAG overview", url="https://example.com", snippet="Demo snippet.")
    ], source="offline")
