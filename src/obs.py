import os, json, uuid, structlog
from datetime import datetime

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
structlog.configure(wrapper_class=structlog.make_filtering_bound_logger(getattr(structlog, LOG_LEVEL, structlog.INFO)))
log = structlog.get_logger()

AUDIT_PATH = "agent_audit.jsonl"

def new_trace_id() -> str:
    return str(uuid.uuid4())

def audit_event(event: dict):
    event = {"ts": datetime.utcnow().isoformat() + "Z", **event}
    with open(AUDIT_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")

def log_agent_call(parent: str, target: str, trace_id: str, payload: dict):
    log.info("agent.call", parent=parent, target=target, trace_id=trace_id, **payload)
    audit_event({"kind": "agent.call", "parent": parent, "target": target, "trace_id": trace_id, **payload})
