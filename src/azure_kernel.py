import os
from dotenv import load_dotenv
from semantic_kernel import Kernel

# Note: connector class names can vary by SK version.
# In many recent builds you'll see AzureChatCompletion and AzureTextEmbedding classes:
from semantic_kernel.connectors.ai.open_ai import (
    AzureChatCompletion,
    AzureTextEmbedding,
)

load_dotenv()

AZ_ENDPOINT  = os.getenv("AZURE_OPENAI_ENDPOINT")
AZ_API_KEY   = os.getenv("AZURE_OPENAI_API_KEY")
AZ_CHAT_DEP  = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini")
AZ_EMB_DEP   = os.getenv("AZURE_OPENAI_EMBED_DEPLOYMENT", "text-embedding-3-small")

def build_kernel() -> Kernel:
    kernel = Kernel()
    # Chat LLM
    kernel.add_service(
        AzureChatCompletion(
            deployment_name=AZ_CHAT_DEP,
            api_key=AZ_API_KEY,
            endpoint=AZ_ENDPOINT,
        )
    )
    # Embeddings (used by our toy retriever)
    kernel.add_service(
        AzureTextEmbedding(
            deployment_name=AZ_EMB_DEP,
            api_key=AZ_API_KEY,
            endpoint=AZ_ENDPOINT,
        )
    )
    return kernel
