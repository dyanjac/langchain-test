import requests

from config import settings


def get_comprobantes(fecha_inicio, fecha_fin):
    if not settings.jwt_token:
        raise ValueError("JWT_TOKEN no está configurado")

    fecha_inicio_iso = f"{fecha_inicio}T00:00:00.000Z"
    fecha_fin_iso = f"{fecha_fin}T23:59:59.000Z"

    headers = {
        "Authorization": f"Bearer {settings.jwt_token}",
        "Content-Type": "application/json",
    }

    params = {
        "first": 0,
        "rows": 100,
        "fecha_emision_inicio": fecha_inicio_iso,
        "fecha_emision_fin": fecha_fin_iso,
        "page": 0,
        "size": 100,
    }

    response = requests.get(
        settings.comprobantes_url,
        headers=headers,
        params=params,
        timeout=30,
    )
    response.raise_for_status()
    return response.json()
