"""
RouterAgent (SK Planner Version) — Solo Learning Challenge

Goal:
- Replace our custom LLM JSON/tool router with an SK "planner/orchestrator" that
  decides which callable skills to use (call_search / call_rag) based on the user query.
- Keep existing SearchAgent and AzureSearchRagAgent unchanged.
- Preserve ACL checks and observability (trace IDs + logs).

What you'll learn:
- How to register Python callables as "skills" (functions) on the SK Kernel.
- How to use an SK planner (e.g., Stepwise/Action planner — names vary by SK version)
  to pick and invoke those skills automatically (no manual if/else).
- How to keep enterprise concerns: typed IO, ACL, and logging.

Acceptance Criteria:
1) Router exposes two skills: call_search(query, trace_id), call_rag(query, trace_id).
2) A planner chooses one or both for a given user prompt.
3) Each skill logs with the same trace_id and enforces ACL before calling the agent.
4) Works with our existing agents/Search/RAG (no changes to those files).
"""

from typing import Any, Awaitable, Callable

# Pydantic for input/output validation
from pydantic import BaseModel, constr, validator
    query: constr(min_length=1)
    trace_id: constr(min_length=1)

    @validator('trace_id')
    def trace_id_not_empty(cls, v):
        if not v.strip():
            raise ValueError('trace_id must not be empty or whitespace')
        return v

class AgentResponse(BaseModel):
    result: str

from semantic_kernel import Kernel
from semantic_kernel.planners import StepwisePlanner as SKPlanner
from ..obs import log_agent_call, new_trace_id
from ..acl import ensure_allowed

class SkPlannerRouterAgent:
    def __init__(
        self,
        kernel: Kernel,
        search_agent: Any,
        rag_agent: Any,
        name: str = "RouterAgent(SK)"
    ):
        self.kernel = kernel
        self.search = search_agent
        self.rag = rag_agent
        self.name = name
        self.planner = SKPlanner(self.kernel, service_id="sk-planner")

        # Register callable skills on the kernel (two thin wrappers):
        async def _call_search(input_data: dict) -> dict:
            validated = QueryInput(**input_data)
            ensure_allowed(self.name, "SearchAgent")
            log_agent_call(self.name, "SearchAgent", validated.trace_id, {"decision": "search"})
            result = await self.search.handle(validated.query, validated.trace_id)
            return AgentResponse(result=result).dict()

        async def _call_rag(input_data: dict) -> dict:
            validated = QueryInput(**input_data)
            ensure_allowed(self.name, "RagAgent")
            log_agent_call(self.name, "RagAgent", validated.trace_id, {"decision": "rag"})
            result = await self.rag.handle(validated.query, validated.trace_id)
            return AgentResponse(result=result).dict()

        # Register both skills under the same plugin/namespace for clarity
        self.kernel.add_function(_call_search, plugin_name="Routing", function_name="call_search")
        self.kernel.add_function(_call_rag, plugin_name="Routing", function_name="call_rag")

        # System prompt for planner
        self.system_hint = (
            "You can call Routing.call_search for web/current events; "
            "Routing.call_rag for internal docs/policy. "
            "Use both if the user needs both perspectives."
        )

    async def handle(self, query: str, trace_id: str | None = None) -> str:
        """Handle a user query by routing through the SK planner, using Pydantic for validation."""
        trace_id = trace_id or new_trace_id()
        log_agent_call(self.name, "planner", trace_id, {"stage": "plan.start", "query": query})

        try:
            plan = await self.planner.create_plan_async(goal=f"{self.system_hint}\nUser: {query}")
            result = await self.planner.execute_plan_async(plan)
            merged = str(result) if result else "(no output from planner)"
        except Exception as e:
            log_agent_call(self.name, "planner", trace_id, {"stage": "plan.error", "error": str(e)})
            merged = f"Planner error: {e}"

        log_agent_call(self.name, "planner", trace_id, {"stage": "plan.done"})
        return AgentResponse(result=f"**RouterAgent(SK Planner)**:\n{merged}\n\n— orchestrated by SK planner").json()
