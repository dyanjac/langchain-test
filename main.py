import os
from typing import Literal
from tavily import TavilyClient
from deepagents import create_deep_agent

# cliente de búsqueda
tavily_client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

def internet_search(query: str):
    """
    Eres un asistente experto en sistemas empresariales.

    Tu objetivo es:
    - responder de forma clara y técnica
    - priorizar precisión sobre creatividad
    - usar herramientas cuando necesites datos externos
    - explicar paso a paso cuando sea necesario

    Si no sabes algo, usa herramientas disponibles.
    """
    return tavily_client.search(query, max_results=3)

# agente
agent = create_deep_agent(
    model="ollama:qwen2.5:72b",  # usa tu modelo real
    tools=[internet_search],
    system_prompt="Eres un asistente experto."
)

# ejecutar
result = agent.invoke({
    "messages": [
        {"role": "user", "content": "¿Qué es LangChain? , repsonde en solo 1 linea"}
    ]
})

print(result["messages"][-1].content)