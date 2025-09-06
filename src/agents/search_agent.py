from semantic_kernel import Kernel
from ..tools.web_search import web_search
from ..obs import log_agent_call

class WebSearchAgent:
    def __init__(self, kernel: Kernel, name="WebSearchAgent"):
        self.kernel = kernel
        self.name = name

    async def handle(self, query: str, trace_id: str) -> str:
        log_agent_call(self.name, "web_search", trace_id, {"stage":"search"})
        sr = web_search(query, top_k=5)
        bullets = "\n".join([f"- [{r.title}]({r.url}) — {r.snippet}" for r in sr.results])
        return f"**{self.name}** results for: _{sr.query}_\n{bullets}"
