from typing import List
from semantic_kernel import Kernel
from ..azure_search_client import AiSearch
from ..schemas import RetrievalHit
from ..obs import log_agent_call, new_trace_id

class AzureSearchRagAgent:
    def __init__(self, kernel: Kernel, name="RagAgent"):
        self.kernel = kernel
        self.name = name
        self.search = AiSearch()

    async def handle(self, query: str, trace_id: str) -> str:
        # 1) retrieve
        hits_raw = self.search.search(query, top=5)
        if not hits_raw:
            log_agent_call(self.name, "self", trace_id, {"stage":"retrieve","hits":0})
            return f"**{self.name}**: No internal results."
        # 2) format context
        context = "\n\n".join([f"[{i+1}] {h['title']}\n{h['content'][:600]}" for i,h in enumerate(hits_raw)])
        sources = [h["source"] for h in hits_raw if h.get("source")]
        # 3) ask LLM to answer from context
        chat = self.kernel.get_service(type="chat-completion")
        prompt = (
            "You are a RAG agent answering from internal enterprise docs.\n"
            "Answer concisely using ONLY the context. If unsure, say you don't know.\n\n"
            f"Context:\n{context}\n\nUser question: {query}\nAnswer:"
        )
        log_agent_call(self.name, "chat-completion", trace_id, {"stage":"answer"})
        answer = await chat.complete_text_async(prompt)
        return f"**{self.name}** (Azure AI Search):\n{answer}\n\nSources:\n" + "\n".join(f"- {s}" for s in sources)
