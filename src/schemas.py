from typing import List, Optional, Literal
from pydantic import BaseModel, HttpUrl, Field

# --- Tool IO: Web search ---
class SearchResult(BaseModel):
    title: str
    url: HttpUrl
    snippet: str = ""

class SearchResults(BaseModel):
    query: str
    results: List[SearchResult]
    source: str = "web"

# --- RAG retrieval hits (for Azure AI Search or others) ---
class RetrievalHit(BaseModel):
    text: str
    doc_id: str
    source_path: Optional[str] = None
    score: float

# --- Cross-agent envelopes (A2A contracts) ---
class RouteDecision(BaseModel):
    route: Literal["search", "rag", "both"]

class AgentMessage(BaseModel):
    """Message passed between agents (kept minimal)."""
    role: Literal["user","system","agent"] = "agent"
    content: str

class FinalAnswer(BaseModel):
    route: Literal["search","rag","both"]
    text: str
    sources: List[str] = Field(default_factory=list)
