from ..acl import ensure_allowed
from ..obs import log_agent_call, new_trace_id

class SupervisorAgent:
    """Sits above Router; could enforce cost/latency/compliance policies."""
    def __init__(self, router, name="SupervisorAgent"):
        self.router = router
        self.name = name

    async def handle_request(self, user_query: str) -> str:
        trace_id = new_trace_id()
        ensure_allowed(self.name, "routeragent")
        log_agent_call(self.name, "RouterAgent", trace_id, {"objective":"answer_user"})
        return await self.router.handle(user_query, trace_id)
