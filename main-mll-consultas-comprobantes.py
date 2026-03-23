import os
import requests
from deepagents import create_deep_agent
from langchain_ollama import ChatOllama
from dotenv import load_dotenv
from datetime import datetime
from langchain_groq import ChatGroq

model = ChatGroq(
    model="llama-3.1-8b-instant",  # ⚡ recomendado
    temperature=0.2
)
load_dotenv()

# =========================
# CONFIGURACIÓN
# =========================

OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://172.16.0.8:11434")
JWT_TOKEN = os.getenv("JWT_TOKEN")

# =========================
# MODELO (OLLAMA REMOTO)
# =========================

model = ChatOllama(
    model="qwen2.5:72b",  # cambia si quieres
    base_url=OLLAMA_URL,
    temperature=0.2
)

# =========================
# TOOL: CONSULTA COMPROBANTES
# =========================
from datetime import datetime
import calendar

def get_month_range(year, month):
    last_day = calendar.monthrange(year, month)[1]
    return f"{year}-{month:02d}-01", f"{year}-{month:02d}-{last_day}"


def interpretar_fecha(texto):
    texto = texto.lower()
    year = datetime.now().year

    if "marzo" in texto:
        return get_month_range(year, 3)

    if "abril" in texto:
        return get_month_range(year, 4)

    if "hoy" in texto:
        today = datetime.now().strftime("%Y-%m-%d")
        return today, today

    return None, None

def get_comprobantes(fecha_inicio: str, fecha_fin: str):
    """
    Consulta comprobantes electrónicos.

    Parámetros:
    - fecha_inicio: fecha en formato YYYY-MM-DD
    - fecha_fin: fecha en formato YYYY-MM-DD

    Si no se envían fechas, usa últimos 30 días.
    """
        # convertir a formato API
    fecha_inicio_iso = f"{fecha_inicio}T00:00:00.000Z"
    fecha_fin_iso = f"{fecha_fin}T23:59:59.000Z"
    url = "https://qa.tefacturo.pe/comprobantesapi/comprobante/emisor/20538265986/comprobantes"

    headers = {
        "Authorization": f"Bearer {JWT_TOKEN}",
        "Content-Type": "application/json"
    }

    params = {
        "first": 0,
        "rows": 10,
        "fecha_emision_inicio": fecha_inicio_iso,
        "fecha_emision_fin": fecha_fin_iso,
        "page": 0,
        "size": 10
    }
    print("📤 PARAMS:", params)
    response = requests.get(url, headers=headers, params=params)
    print("📥 STATUS:", response.status_code)
    print("📥 RESPONSE:", response.text[:500])  # solo parte
    return response.json()

# =========================
# SYSTEM PROMPT
# =========================

system_prompt = """
Eres un asistente especializado en comprobantes electrónicos.

## INTERPRETACIÓN DE FECHAS

Debes convertir lenguaje natural a fechas:

- "marzo" → 2026-03-01 a 2026-03-31
- "último mes" → últimos 30 días
- "hoy" → fecha actual
- "este año" → enero a hoy

## REGLAS

- Siempre convierte fechas antes de usar herramientas
- Usa formato YYYY-MM-DD
- Usa la herramienta get_comprobantes para obtener datos reales

## EJEMPLOS

Usuario: "comprobantes de marzo"
→ get_comprobantes("2026-03-01", "2026-03-31")

Usuario: "últimos comprobantes"
→ get_comprobantes(últimos 30 días)

No inventes datos. Usa herramientas.
"""

# =========================
# AGENTE
# =========================

agent = create_deep_agent(
    model=model,
    tools=[get_comprobantes],
    system_prompt=system_prompt
)

# =========================
# EJECUCIÓN
# =========================

if __name__ == "__main__":
    while True:
        user_input = input("👉 Tú: ")

        # 👇 NUEVO: interceptar fechas
        fecha_inicio, fecha_fin = interpretar_fecha(user_input)

        if fecha_inicio and fecha_fin:
            print("🧠 Fecha interpretada:", fecha_inicio, fecha_fin)

            result = get_comprobantes(fecha_inicio, fecha_fin)

            print("🤖 Resultado directo:", result)

        else:
            # fallback al agente
            result = agent.invoke({
                "messages": [
                    {"role": "user", "content": user_input}
                ]
            })

            print("🤖:", result["messages"][-1].content)