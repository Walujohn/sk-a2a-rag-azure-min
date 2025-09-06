# sk-a2a-rag-azure-min

Azure-flavored **Semantic Kernel (SK) Agent Framework** demo showing **A2A orchestration**, **LLM-driven routing**, **typed contracts (pydantic)**, **observability & ACL**, and **RAG on Azure AI Search**. Designed for cert prep and quick reading rather than full prod readiness.

## What this demonstrates

- **A2A orchestration:** `SupervisorAgent → RouterAgent (LLM) → SearchAgent / RagAgent`
- **LLM-driven routing:** Router decides Search vs RAG vs Both (JSON or tool/function-calling style)
- **Conversation history:** Router uses SK `ChatHistory` to keep context
- **Typed contracts:** `SearchResults`, `RetrievalHit`, `RouteDecision`, `FinalAnswer` (pydantic)
- **Schema enforcement:** `pydantic.ai` guards the router’s JSON
- **Access control (ACL):** which agent can call which (simple env-driven rules)
- **Observability:** per-request **trace IDs**, structured logs, and a JSONL audit (`agent_audit.jsonl`)
- **RAG:** `AzureSearchRagAgent` retrieves from **Azure AI Search** (durable, tenant-internal)


