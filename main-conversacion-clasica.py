from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage

llm = ChatOllama(
    model="gpt-oss:20b",  # o el que tengas
    base_url="http://172.16.0.8:11434"
)

chat_history = []

def chat(user_input):
    global chat_history

    print("➡️ Usuario:", user_input)

    chat_history.append(HumanMessage(content=user_input))

    print("📤 Enviando a modelo...")
    response = llm.invoke(chat_history)

    print("📥 Respuesta cruda:", response)

    chat_history.append(AIMessage(content=response.content))

    return response.content


print("---- TEST ----")
print(chat("Hola, soy Andy"))
print(chat("¿Cómo me llamo?"))