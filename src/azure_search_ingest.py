import os, glob, hashlib
from typing import List, Dict
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    ComplexField, SearchIndex, SimpleField, SearchableField, SearchSuggester,
)

ENDPOINT = os.getenv("AZ_SEARCH_ENDPOINT")
INDEX    = os.getenv("AZ_SEARCH_INDEX", "cdc-kb")
KEY      = os.getenv("AZ_SEARCH_KEY")
DATA_DIR = os.getenv("DATA_DIR", "data")

def _hash_id(path: str) -> str:
    return hashlib.sha1(path.encode("utf-8")).hexdigest()

def ensure_index():
    ic = SearchIndexClient(ENDPOINT, AzureKeyCredential(KEY))
    fields = [
        SimpleField(name="id", type="Edm.String", key=True),
        SearchableField(name="title", type="Edm.String", sortable=True, analyzer_name="en.lucene"),
        SearchableField(name="content", type="Edm.String", analyzer_name="en.lucene"),
        SimpleField(name="source", type="Edm.String"),
    ]
    index = SearchIndex(name=INDEX, fields=fields, suggesters=[SearchSuggester(name="sg", source_fields=["title"])])
    try:
        ic.get_index(INDEX)
    except Exception:
        ic.create_index(index)

def collect_docs() -> List[Dict]:
    paths = sorted(glob.glob(os.path.join(DATA_DIR, "**/*.*"), recursive=True))
    docs = []
    for p in paths:
        if not p.lower().endswith((".md", ".txt")): 
            continue
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        title = os.path.basename(p)
        docs.append({
            "id": _hash_id(p),
            "title": title,
            "content": text,
            "source": p,
        })
    return docs

def upload(docs: List[Dict]):
    sc = SearchClient(ENDPOINT, INDEX, AzureKeyCredential(KEY))
    # upload in small batches
    B = 1000
    for i in range(0, len(docs), B):
        batch = docs[i:i+B]
        sc.upload_documents(documents=batch)

if __name__ == "__main__":
    if not all([ENDPOINT, KEY]):
        raise RuntimeError("Set AZ_SEARCH_ENDPOINT and AZ_SEARCH_KEY in your .env")
    ensure_index()
    docs = collect_docs()
    if not docs:
        print("No .md/.txt files found under data/. Add a few and rerun.")
    else:
        upload(docs)
        print(f"Uploaded {len(docs)} docs to index '{INDEX}'.")
