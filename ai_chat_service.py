import json
import re
from collections import defaultdict
from dataclasses import dataclass, field
from threading import Lock
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from comprobantes_client import get_comprobantes
from invoice_context import construir_contexto_facturas
from llm_client import get_llm


MAX_HISTORY_MESSAGES = 12


@dataclass
class ChatSessionState:
    messages: list[Any] = field(default_factory=list)
    last_date_range: tuple[str, str] | None = None


_sessions: dict[str, ChatSessionState] = defaultdict(ChatSessionState)
_sessions_lock = Lock()
_llm = None
_llm_lock = Lock()


def _get_llm():
    global _llm
    if _llm is None:
        with _llm_lock:
            if _llm is None:
                _llm = get_llm()
    return _llm


def _clean_json(raw_content: str) -> str:
    cleaned = raw_content.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def _build_parser_prompt(
    pregunta: str,
    last_date_range: tuple[str, str] | None,
) -> SystemMessage:
    previous_range = (
        f"Ultimo rango confirmado: {last_date_range[0]} a {last_date_range[1]}."
        if last_date_range
        else "No hay un rango confirmado previamente."
    )

    return SystemMessage(
        content=f"""
Eres un asistente que convierte conversaciones de negocio en una instruccion JSON
para consultar comprobantes. Usa el historial para resolver referencias como
"ese mes", "ese rango", "el mismo periodo" o preguntas de seguimiento.

{previous_range}

Devuelve exclusivamente un JSON valido con esta forma:
{{
  "usar_comprobantes": true,
  "fecha_inicio": "YYYY-MM-DD" o null,
  "fecha_fin": "YYYY-MM-DD" o null,
  "requiere_aclaracion": false,
  "mensaje_aclaracion": null,
  "consulta_normalizada": "pregunta reescrita con contexto resuelto"
}}

Reglas:
- Si la consulta es saludo o conversacion general, usa "usar_comprobantes": false.
- Si falta una fecha y no se puede inferir del historial, usa "requiere_aclaracion": true.
- Si la fecha puede inferirse del historial, completala.
- No agregues texto fuera del JSON.
- La pregunta actual del usuario es: {pregunta}
""".strip()
    )


def _parse_user_request(
    session: ChatSessionState,
    pregunta: str,
) -> dict[str, Any]:
    messages = [_build_parser_prompt(pregunta, session.last_date_range)]
    messages.extend(session.messages[-MAX_HISTORY_MESSAGES:])
    messages.append(HumanMessage(content=pregunta))

    raw_response = _get_llm().invoke(messages)
    parsed = json.loads(_clean_json(raw_response.content))

    if not isinstance(parsed, dict):
        raise ValueError("El modelo no devolvio un objeto JSON valido")

    parsed.setdefault("usar_comprobantes", True)
    parsed.setdefault("fecha_inicio", None)
    parsed.setdefault("fecha_fin", None)
    parsed.setdefault("requiere_aclaracion", False)
    parsed.setdefault("mensaje_aclaracion", None)
    parsed.setdefault("consulta_normalizada", pregunta)
    return parsed


def _build_answer_messages(
    session: ChatSessionState,
    pregunta: str,
    consulta_normalizada: str,
    contexto_facturas: str | None,
    fecha_inicio: str | None,
    fecha_fin: str | None,
) -> list[Any]:
    if contexto_facturas:
        system_content = f"""
Eres un asistente de analitica de comprobantes.
Responde en espanol de forma clara y breve usando solo la informacion entregada.

Reglas:
- Usa el historial para mantener continuidad en la conversacion.
- Si la informacion no esta en los comprobantes, dilo explicitamente.
- No inventes clientes, vendedores, montos, estados ni fechas.
- Si haces un calculo, debe basarse solo en los datos entregados.
- El rango consultado es {fecha_inicio} a {fecha_fin}.

Comprobantes disponibles:
{contexto_facturas}
""".strip()
    else:
        system_content = """
Eres un asistente conversacional de negocio.
Responde en espanol, de forma breve y natural, manteniendo el contexto del chat.
Si el usuario pide informacion de comprobantes y no hay datos suficientes, pidelos.
""".strip()

    messages = [SystemMessage(content=system_content)]
    messages.extend(session.messages[-MAX_HISTORY_MESSAGES:])
    messages.append(
        HumanMessage(
            content=(
                f"Consulta original: {pregunta}\n"
                f"Consulta normalizada: {consulta_normalizada}"
            )
        )
    )
    return messages


def procesar_consulta_ia(user_input: str, session_id: str) -> dict[str, Any]:
    with _sessions_lock:
        session = _sessions[session_id]

    parsed_request = _parse_user_request(session, user_input)

    if parsed_request["requiere_aclaracion"]:
        respuesta = parsed_request["mensaje_aclaracion"] or (
            "Necesito que me indiques el rango de fechas para consultar los comprobantes."
        )
        with _sessions_lock:
            session.messages.append(HumanMessage(content=user_input))
            session.messages.append(AIMessage(content=respuesta))
            session.messages[:] = session.messages[-MAX_HISTORY_MESSAGES:]
        return {
            "respuesta": respuesta,
            "session_id": session_id,
            "metadata": {
                "usa_ia": True,
                "usar_comprobantes": False,
                "requiere_aclaracion": True,
            },
        }

    fecha_inicio = parsed_request["fecha_inicio"]
    fecha_fin = parsed_request["fecha_fin"]
    contexto_facturas = None
    registros_consultados = 0

    if parsed_request["usar_comprobantes"]:
        if not fecha_inicio or not fecha_fin:
            raise ValueError(
                "La IA no pudo resolver un rango de fechas valido para consultar comprobantes"
            )

        data = get_comprobantes(fecha_inicio, fecha_fin)
        resultados = data.get("result", [])
        registros_consultados = len(resultados)

        if not resultados:
            respuesta = (
                f"No se encontraron comprobantes entre {fecha_inicio} y {fecha_fin}."
            )
            with _sessions_lock:
                session.last_date_range = (fecha_inicio, fecha_fin)
                session.messages.append(HumanMessage(content=user_input))
                session.messages.append(AIMessage(content=respuesta))
                session.messages[:] = session.messages[-MAX_HISTORY_MESSAGES:]
            return {
                "respuesta": respuesta,
                "session_id": session_id,
                "metadata": {
                    "usa_ia": True,
                    "usar_comprobantes": True,
                    "fecha_inicio": fecha_inicio,
                    "fecha_fin": fecha_fin,
                    "registros_consultados": 0,
                },
            }

        contexto_facturas = construir_contexto_facturas(resultados)

    answer_messages = _build_answer_messages(
        session=session,
        pregunta=user_input,
        consulta_normalizada=parsed_request["consulta_normalizada"],
        contexto_facturas=contexto_facturas,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
    )
    response = _get_llm().invoke(answer_messages)
    respuesta = response.content

    with _sessions_lock:
        if fecha_inicio and fecha_fin:
            session.last_date_range = (fecha_inicio, fecha_fin)
        session.messages.append(HumanMessage(content=user_input))
        session.messages.append(AIMessage(content=respuesta))
        session.messages[:] = session.messages[-MAX_HISTORY_MESSAGES:]

    metadata = {
        "usa_ia": True,
        "usar_comprobantes": parsed_request["usar_comprobantes"],
        "consulta_normalizada": parsed_request["consulta_normalizada"],
        "registros_consultados": registros_consultados,
    }
    if fecha_inicio and fecha_fin:
        metadata["fecha_inicio"] = fecha_inicio
        metadata["fecha_fin"] = fecha_fin
        metadata["registros_enviados_al_modelo"] = min(registros_consultados, 25)

    return {
        "respuesta": respuesta,
        "session_id": session_id,
        "metadata": metadata,
    }
