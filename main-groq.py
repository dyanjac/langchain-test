from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    model="llama-3.1-8b-instant"  # rápido y bueno para empezar
)

response = llm.invoke("Explícame qué es LangChain en 2 líneas")

print(response.content)