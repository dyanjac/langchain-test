import os
import requests
from deepagents import create_deep_agent
from dotenv import load_dotenv
from datetime import datetime
import calendar

load_dotenv()

USE_GROQ = True

# =========================
# CONFIGURACIÓN
# =========================

OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://172.16.0.8:11434")
JWT_TOKEN = os.getenv("JWT_TOKEN")

if not JWT_TOKEN:
    raise ValueError("JWT_TOKEN no está configurado")

# =========================
# MODELO
# =========================

if USE_GROQ:
    from langchain_groq import ChatGroq
    model = ChatGroq(model="llama-3.1-8b-instant", temperature=0.2)
    llm = model
else:
    from langchain_ollama import ChatOllama
    model = ChatOllama(
        model="qwen2.5:72b",
        base_url=OLLAMA_URL,
        temperature=0.2
    )
    llm = model

# =========================
# FECHAS
# =========================

MESES = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4,
    "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
    "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12
}

def get_month_range(year, month):
    last_day = calendar.monthrange(year, month)[1]
    return f"{year}-{month:02d}-01", f"{year}-{month:02d}-{last_day}"

def interpretar_fecha(texto):
    texto = texto.lower()
    year = datetime.now().year

    # 🔥 rango: "enero a marzo"
    for m1 in MESES:
        for m2 in MESES:
            if f"{m1} a {m2}" in texto or f"{m1} hasta {m2}" in texto:
                inicio_mes = MESES[m1]
                fin_mes = MESES[m2]

                fecha_inicio = f"{year}-{inicio_mes:02d}-01"
                last_day = calendar.monthrange(year, fin_mes)[1]
                fecha_fin = f"{year}-{fin_mes:02d}-{last_day}"

                return fecha_inicio, fecha_fin

    # 🔹 mes simple
    for mes in MESES:
        if mes in texto:
            return get_month_range(year, MESES[mes])

    # 🔹 hoy
    if "hoy" in texto:
        today = datetime.now().strftime("%Y-%m-%d")
        return today, today

    return None, None


# =========================
# TOOL: CONSULTA COMPROBANTES
# =========================

def get_comprobantes(fecha_inicio: str, fecha_fin: str):
    """
    Consulta comprobantes electrónicos en un rango de fechas.
    """

    fecha_inicio_iso = f"{fecha_inicio}T00:00:00.000Z"
    fecha_fin_iso = f"{fecha_fin}T23:59:59.000Z"

    url = "https://qa.tefacturo.pe/comprobantesapi/comprobante/emisor/20538265986/comprobantes"

    headers = {
        "Authorization": f"Bearer {JWT_TOKEN}",
        "Content-Type": "application/json"
    }

    params = {
        "first": 0,
        "rows": 100,  # 🔥 importante para análisis
        "fecha_emision_inicio": fecha_inicio_iso,
        "fecha_emision_fin": fecha_fin_iso,
        "page": 0,
        "size": 100
    }

    print("📤 PARAMS:", params)

    response = requests.get(url, headers=headers, params=params)

    print("📥 STATUS:", response.status_code)
    print("📥 RESPONSE:", response.text[:300])

    return response.json()


# =========================
# SYSTEM PROMPT
# =========================

system_prompt = """
Eres un analista de datos empresariales especializado en comprobantes electrónicos.

Tu trabajo es analizar datos y responder preguntas como:

- ventas por vendedor
- top clientes
- volumen de ventas
- tendencias

Reglas:
- Usa los datos proporcionados
- No inventes información
- Responde claro y directo
- Resume resultados
"""


# =========================
# AGENTE
# =========================

agent = create_deep_agent(
    model=model,
    tools=[],  # 🔥 ya no usamos tool aquí, usamos data directa
    system_prompt=system_prompt
)


# =========================
# EJECUCIÓN
# =========================

if __name__ == "__main__":
    while True:
        user_input = input("👉 Tú: ")

        fecha_inicio, fecha_fin = interpretar_fecha(user_input)

        if fecha_inicio and fecha_fin:
            print("🧠 Fecha interpretada:", fecha_inicio, fecha_fin)

            data = get_comprobantes(fecha_inicio, fecha_fin)

            # 🔥 SOLO enviar parte útil al modelo
            resultados = data.get("result", [])[:50]
            response = llm.invoke(f"""
                Analiza estos comprobantes y responde:

                Pregunta:
                {user_input}

                Datos:
                {resultados}
                """)

            print("🤖:", response.content)
        #             response = agent.invoke({
        #                 "messages": [
        #                     {
        #                         "role": "user",
        #                         "content": f"""
        # Analiza estos comprobantes y responde:

        # Pregunta:
        # {user_input}

        # Datos:
        # {resultados}
        # """
        #                     }
        #                 ]
        #             })

        else:
            print("⚠️ No se pudo interpretar la fecha. Intenta algo como:")
            print("   - 'comprobantes de marzo'")
            print("   - 'enero a marzo ventas'")