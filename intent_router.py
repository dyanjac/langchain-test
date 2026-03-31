def detectar_intencion(texto):
    texto = texto.lower()

    if "vendedor" in texto and "ventas" in texto:
        return "top_vendedor"

    return "consulta_general"
