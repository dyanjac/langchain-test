from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from requests import HTTPError

from ai_chat_service import procesar_consulta_ia
from service import procesar_consulta


app = FastAPI(title="Comprobantes Analytics API")


class Query(BaseModel):
    pregunta: str


class AIQuery(BaseModel):
    pregunta: str
    session_id: str | None = None


@app.post("/chat")
def chat(query: Query):
    try:
        return procesar_consulta(query.pregunta)
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except HTTPError as exc:
        detail = exc.response.text if exc.response is not None else str(exc)
        raise HTTPException(status_code=502, detail=detail) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/chat/ia")
def chat_ia(query: AIQuery):
    try:
        session_id = query.session_id or str(uuid4())
        return procesar_consulta_ia(query.pregunta, session_id)
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except HTTPError as exc:
        detail = exc.response.text if exc.response is not None else str(exc)
        raise HTTPException(status_code=502, detail=detail) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
