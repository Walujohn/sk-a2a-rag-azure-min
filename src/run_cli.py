import asyncio
from azure_kernel import build_kernel
from agents.search_agent import WebSearchAgent
from agents.rag_ai_search_agent import AzureSearchRagAgent
from agents.router_agent_llm import LlmRouterAgent
from agents.supervisor_agent import SupervisorAgent

async def main():
    kernel = build_kernel()
    search = WebSearchAgent(kernel)
    rag = AzureSearchRagAgent(kernel)
    router = LlmRouterAgent(kernel, search, rag)
    supervisor = SupervisorAgent(router)

    print("Try (CDC-flavored):")
    print("- myth: antibiotics treat flu?")
    print("- weekly situation brief on influenza")
    print("- compare isolation guidance for influenza vs RSV")

    while True:
        q = input("\n> ").strip()
        if q.lower() in {"q","quit","exit"}: break
        out = await supervisor.handle_request(q)
        print("\n" + out + "\n")

if __name__ == "__main__":
    asyncio.run(main())


