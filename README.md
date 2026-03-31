# Comprobantes Analytics API

Servicio FastAPI con dos flujos:

- `POST /chat`: backend deterministico para interpretar fechas y consultar comprobantes.
- `POST /chat/ia`: flujo conversacional con IA para interpretar la consulta del chat y mantener contexto por sesion.

## Variables de entorno

- `JWT_TOKEN`
- `OLLAMA_BASE_URL` o `GROQ_API_KEY`

## Ejecutar

```bash
uvicorn app:app --reload
```

## Endpoint

`POST /chat`

```json
{
  "pregunta": "Desde enero a marzo quien fue el vendedor con mas ventas"
}
```

`POST /chat/ia`

```json
{
  "pregunta": "Quien fue el vendedor con mas ventas en marzo",
  "session_id": "demo-sesion-1"
}
```

Para mantener contexto, reutiliza el mismo `session_id` en los siguientes mensajes. Si no lo envias, el API genera uno nuevo y lo devuelve en la respuesta.
