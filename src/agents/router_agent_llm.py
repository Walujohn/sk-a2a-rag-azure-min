import json
from semantic_kernel import Kernel
from semantic_kernel.contents.chat_history import ChatHistory
from pydantic_ai import Agent as PydAgent
from ..schemas import RouteDecision, FinalAnswer
from ..acl import ensure_allowed
from ..obs import log_agent_call

ROUTER_SYS = """You are a routing agent in an enterprise multi-agent system.
Choose the best route:
- "search" for web/current events.
- "rag" for internal docs/policy knowledge.
- "both" when both perspectives are needed.
Return ONLY JSON: {"route": "<search|rag|both>"}."""

class LlmRouterAgent:
    def __init__(self, kernel: Kernel, search_agent, rag_agent, name="RouterAgent"):
        self.kernel = kernel
        self.search = search_agent
        self.rag = rag_agent
        self.name = name
        self.history = ChatHistory()  # SK conversation memory (simple)

        # pydantic.ai guard to coerce/repair JSON
        self.guard = PydAgent("openai:gpt-4o-mini", system_prompt="Output ONLY valid JSON for RouteDecision.")

    async def handle(self, query: str, trace_id: str) -> str:
        # keep a running convo history (helps LLM routing)
        self.history.add_user_message(query)
        chat = self.kernel.get_service(type="chat-completion")
        prompt = f"{ROUTER_SYS}\nUser: {query}\nJSON:"
        log_agent_call(self.name, "chat-completion", trace_id, {"stage":"route"})
        raw = await chat.complete_text_async(prompt, history=self.history)  # some SK versions accept history
        try:
            # enforce JSON shape via pydantic.ai (repairs invalid)
            decision: RouteDecision = RouteDecision.model_validate_json(
                await self.guard.run(f"Validate this JSON for RouteDecision: {raw}\nReturn only JSON:")
            )
        except Exception:
            decision = RouteDecision(route="both")

        if decision.route == "search":
            ensure_allowed(self.name, "searchagent")
            log_agent_call(self.name, "SearchAgent", trace_id, {"decision":"search"})
            s = await self.search.handle(query, trace_id)
            return s + "\n\n— routed by LLM: search"

        if decision.route == "rag":
            ensure_allowed(self.name, "ragagent")
            log_agent_call(self.name, "RagAgent", trace_id, {"decision":"rag"})
            r = await self.rag.handle(query, trace_id)
            return r + "\n\n— routed by LLM: rag"

        # both
        ensure_allowed(self.name, "searchagent")
        ensure_allowed(self.name, "ragagent")
        log_agent_call(self.name, "SearchAgent", trace_id, {"decision":"both"})
        s = await self.search.handle(query, trace_id)
        log_agent_call(self.name, "RagAgent", trace_id, {"decision":"both"})
        r = await self.rag.handle(query, trace_id)
        return f"{r}\n\n{s}\n\n— routed by LLM: both"

