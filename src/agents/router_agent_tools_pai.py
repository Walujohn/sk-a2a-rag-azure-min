# src/agents/router_agent_tools_pai.py
from pydantic import BaseModel
from pydantic_ai import Agent as PydAgent, tool
from ..acl import ensure_allowed
from ..obs import log_agent_call

class RouteReason(BaseModel):
    reason: str

ROUTER_SYS = """You are a routing agent in an enterprise multi-agent system.
Pick exactly ONE tool based on the user query:
- route_to_search for web/current events
- route_to_rag for internal docs/policy
- route_to_both for both
Explain briefly in the 'reason' parameter.
"""

def build_router(search_agent, rag_agent):
    router = PydAgent("openai:gpt-4o-mini", system_prompt=ROUTER_SYS)

    @tool(router)
    async def route_to_search(reason: RouteReason, query: str, trace_id: str) -> str:
        ensure_allowed("RouterAgent", "SearchAgent")
        log_agent_call("RouterAgent", "SearchAgent", trace_id, {"decision":"search","reason":reason.reason})
        return await search_agent.handle(query, trace_id)

    @tool(router)
    async def route_to_rag(reason: RouteReason, query: str, trace_id: str) -> str:
        ensure_allowed("RouterAgent", "RagAgent")
        log_agent_call("RouterAgent", "RagAgent", trace_id, {"decision":"rag","reason":reason.reason})
        return await rag_agent.handle(query, trace_id)

    @tool(router)
    async def route_to_both(reason: RouteReason, query: str, trace_id: str) -> str:
        ensure_allowed("RouterAgent", "SearchAgent"); ensure_allowed("RouterAgent", "RagAgent")
        log_agent_call("RouterAgent", "SearchAgent", trace_id, {"decision":"both","reason":reason.reason})
        s = await search_agent.handle(query, trace_id)
        log_agent_call("RouterAgent", "RagAgent", trace_id, {"decision":"both","reason":reason.reason})
        r = await rag_agent.handle(query, trace_id)
        return f"{r}\n\n{s}\n\n— routed by pydantic.ai tools"

    return router

# usage in run_cli.py:
# router = build_router(search, rag)
# out = await router.run("the user query", query="the user query", trace_id=new_trace_id())
