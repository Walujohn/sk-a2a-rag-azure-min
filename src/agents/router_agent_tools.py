import json
from typing import Any, Dict
from semantic_kernel import Kernel
from ..acl import ensure_allowed
from ..obs import log_agent_call

# Tool spec the model can "call" (conceptually; we parse the response)
TOOLS_SPEC = [
    {
        "type": "function",
        "function": {
            "name": "route_to_search",
            "description": "Use external web search / current events.",
            "parameters": {"type":"object","properties":{"reason":{"type":"string"}},"required":["reason"]}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "route_to_rag",
            "description": "Use internal enterprise docs (Azure AI Search).",
            "parameters": {"type":"object","properties":{"reason":{"type":"string"}},"required":["reason"]}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "route_to_both",
            "description": "Use both web search and internal docs.",
            "parameters": {"type":"object","properties":{"reason":{"type":"string"}},"required":["reason"]}
        }
    }
]

SYS = """You are a routing agent. Choose exactly ONE function to call:
- route_to_search for web/current events
- route_to_rag for internal docs/policy
- route_to_both for both
Explain briefly in the 'reason' parameter."""

class ToolCallingRouterAgent:
    def __init__(self, kernel: Kernel, search_agent, rag_agent, name="RouterAgent"):
        self.kernel, self.search, self.rag, self.name = kernel, search_agent, rag_agent, name

    async def handle(self, query: str, trace_id: str) -> str:
        chat = self.kernel.get_service(type="chat-completion")
        # Many SK builds don’t expose tool-call plumbing directly; emulate:
        prompt = f"{SYS}\nUser: {query}\nReturn a JSON: {{'tool':'<name>','args':{{'reason':'...'}}}}"
        log_agent_call(self.name, "chat-completion", trace_id, {"stage":"route-tools"})
        raw = await chat.complete_text_async(prompt)
        try:
            choice = json.loads(raw.replace("'", '"'))
            tool = choice.get("tool")
        except Exception:
            tool = "route_to_both"

        if tool == "route_to_search":
            ensure_allowed(self.name, "searchagent")
            s = await self.search.handle(query, trace_id)
            return s + "\n\n— routed by tool-call: search"
        if tool == "route_to_rag":
            ensure_allowed(self.name, "ragagent")
            r = await self.rag.handle(query, trace_id)
            return r + "\n\n— routed by tool-call: rag"

        ensure_allowed(self.name, "searchagent"); ensure_allowed(self.name, "ragagent")
        s = await self.search.handle(query, trace_id)
        r = await self.rag.handle(query, trace_id)
        return f"{r}\n\n{s}\n\n— routed by tool-call: both"
