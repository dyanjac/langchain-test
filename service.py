from functools import lru_cache

from analytics import calcular_top_vendedor
from comprobantes_client import get_comprobantes
from date_parser import interpretar_fecha
from invoice_context import construir_contexto_facturas
from intent_router import detectar_intencion
from llm_client import get_llm


@lru_cache(maxsize=1)
def get_response_llm():
    return get_llm()


def procesar_consulta(user_input):
    intencion = detectar_intencion(user_input)
    fecha_inicio, fecha_fin = interpretar_fecha(user_input)

    if not fecha_inicio or not fecha_fin:
        return {
            "respuesta": (
                "No se pudo interpretar la fecha. Intenta algo como "
                "'enero a marzo' o 'ventas de marzo'."
            )
        }

    data = get_comprobantes(fecha_inicio, fecha_fin)
    resultados = data.get("result", [])

    if not resultados:
        return {
            "respuesta": (
                f"No se encontraron comprobantes entre {fecha_inicio} y {fecha_fin}."
            )
        }

    if intencion == "top_vendedor":
        resultado = calcular_top_vendedor(resultados)

        if not resultado:
            return {
                "respuesta": (
                    "Se obtuvieron comprobantes, pero no fue posible calcular "
                    "el vendedor con más ventas."
                )
            }

        response = get_response_llm().invoke(
            f"""
            Responde de forma clara y breve en espanol.

            El vendedor con mayor volumen de ventas fue {resultado['vendedor']}
            con un total de {resultado['total']:.2f} soles.
            El rango analizado fue desde {fecha_inicio} hasta {fecha_fin}.
            """
        )
        return {"respuesta": response.content}

    contexto_facturas = construir_contexto_facturas(resultados)
    response = get_response_llm().invoke(
        f"""
        Responde en espanol de forma clara y breve usando solo la informacion del JSON.

        Reglas:
        - Usa exclusivamente los datos entregados.
        - Si la respuesta no se puede determinar con el JSON, dilo explicitamente.
        - No inventes clientes, vendedores, montos ni estados.
        - No hagas calculos agregados complejos; para eso se requiere una ruta deterministica.

        Pregunta del usuario:
        {user_input}

        Rango consultado:
        {fecha_inicio} a {fecha_fin}

        JSON de facturas:
        {contexto_facturas}
        """
    )
    return {
        "respuesta": response.content,
        "metadata": {
            "intencion": intencion,
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
            "registros_consultados": len(resultados),
            "registros_enviados_al_modelo": min(len(resultados), 25),
        },
    }
