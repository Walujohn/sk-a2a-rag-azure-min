import os

ACL_ROUTER_ALLOWED = set((os.getenv("ACL_ROUTER_ALLOWED", "search,rag") or "").split(","))
ACL_SUPERVISOR_ALLOWED = set((os.getenv("ACL_SUPERVISOR_ALLOWED", "router") or "").split(","))

def is_allowed(caller: str, callee: str) -> bool:
    caller = caller.lower(); callee = callee.lower()
    if caller == "routeragent":
        return callee in ACL_ROUTER_ALLOWED
    if caller == "supervisoragent":
        return callee in ACL_SUPERVISOR_ALLOWED
    # default deny nothing, allow local agents to do their own work
    return True

class AccessDenied(Exception):
    pass

def ensure_allowed(caller: str, callee: str):
    if not is_allowed(caller, callee):
        raise AccessDenied(f"{caller} not permitted to call {callee}")
