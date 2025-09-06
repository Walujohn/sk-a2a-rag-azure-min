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

from typing import Any
from semantic_kernel import Kernel
# NOTE: planner import names vary by version; start with one, adjust if needed:
# from semantic_kernel.planners import ActionPlanner as SKPlanner
# or:
# from semantic_kernel.planners import StepwisePlanner as SKPlanner

from ..obs import log_agent_call, new_trace_id
from ..acl import ensure_allowed
# You will receive actual agent instances (search_agent, rag_agent) from run_cli

class SkPlannerRouterAgent:
    def __init__(self, kernel: Kernel, search_agent, rag_agent, name: str = "RouterAgent(SK)"):
        self.kernel = kernel
        self.search = search_agent
        self.rag = rag_agent
        self.name = name

        # TODO: Initialize your planner here once you confirm the right SK class
        # Example (pseudo; adjust to your SK version):
        # self.planner = SKPlanner(self.kernel, some_config_if_needed)

        # Register callable skills on the kernel (two thin wrappers):
        # HINT: Depending on your SK version, use kernel.add_function or kernel.add_plugin_function
        # to register Python callables under a plugin/namespace like "Routing".
        # Each wrapper should:
        #   - ensure_allowed("RouterAgent(SK)", "SearchAgent" or "RagAgent")
        #   - log_agent_call(self.name, target, trace_id, {...})
        #   - delegate to the underlying agent's handle()
        def _call_search(query: str, trace_id: str) -> str:
            ensure_allowed("RouterAgent(SK)", "SearchAgent")
            log_agent_call(self.name, "SearchAgent", trace_id, {"decision": "search"})
            # In our agents, handle() is async — if SK needs sync callables, you may need to adapt:
            # For learning, you can block on the coroutine or refactor a sync wrapper.
            import asyncio
            return asyncio.get_event_loop().run_until_complete(self.search.handle(query, trace_id))

        def _call_rag(query: str, trace_id: str) -> str:
            ensure_allowed("RouterAgent(SK)", "RagAgent")
            log_agent_call(self.name, "RagAgent", trace_id, {"decision": "rag"})
            import asyncio
            return asyncio.get_event_loop().run_until_complete(self.rag.handle(query, trace_id))

        # TODO: actually register these two functions on the Kernel as skills
        # Example (pseudo):
        # self.kernel.add_function(_call_search, plugin_name="Routing", function_name="call_search")
        # self.kernel.add_function(_call_rag,    plugin_name="Routing", function_name="call_rag")

        # Optional: seed the planner/system prompt describing when to use each skill
        self.system_hint = (
            "You can call Routing.call_search for web/current events; "
            "Routing.call_rag for internal docs/policy. "
            "Use both if the user needs both perspectives."
        )

    async def handle(self, query: str, trace_id: str | None = None) -> str:
        # Ensure a trace_id and log the request:
        trace_id = trace_id or new_trace_id()
        log_agent_call(self.name, "planner", trace_id, {"stage": "plan.start", "query": query})

        # TODO: Ask the planner to devise a plan that may call one or both functions.
        # Pseudo (adjust to SK version):
        # plan = await self.planner.create_plan_async(goal=f"{self.system_hint}\nUser: {query}")
        # result = await self.planner.execute_plan_async(plan)

        # Plan outputs vary; you may need to parse steps or collect function results.
        # Keep it simple for learning: print/return a short merged string with any outputs.
        # Example placeholder until you wire the real planner:
        merged = "(planner output goes here once wired)"
        log_agent_call(self.name, "planner", trace_id, {"stage": "plan.done"})

        return f"**RouterAgent(SK Planner)**:\n{merged}\n\n— orchestrated by SK planner"
