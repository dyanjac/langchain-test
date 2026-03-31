from config import settings


def get_llm():
    if settings.use_groq:
        from langchain_groq import ChatGroq

        return ChatGroq(model="llama-3.1-8b-instant", temperature=0.2)

    from langchain_ollama import ChatOllama

    return ChatOllama(
        model="qwen2.5:72b",
        base_url=settings.ollama_base_url,
        temperature=0.2,
    )
