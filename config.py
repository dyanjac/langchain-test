import os

from dotenv import load_dotenv


load_dotenv()


class Settings:
    jwt_token = os.getenv("JWT_TOKEN")
    ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://172.16.0.8:11434")
    groq_api_key = os.getenv("GROQ_API_KEY")
    use_groq = bool(groq_api_key)
    comprobantes_url = (
        "https://qa.tefacturo.pe/comprobantesapi/comprobante/emisor/"
        "20538265986/comprobantes"
    )


settings = Settings()
