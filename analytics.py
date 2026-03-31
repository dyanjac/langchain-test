def calcular_top_vendedor(data):
    ventas = {}

    for c in data:
        vendedor = (
            c.get("vendedor")
            or c.get("asignado")
            or "SIN_VENDEDOR"
        )
        total = float(c.get("total", 0) or 0)
        ventas[vendedor] = ventas.get(vendedor, 0) + total

    if not ventas:
        return None

    top = max(ventas, key=ventas.get)

    return {
        "vendedor": top,
        "total": ventas[top],
    }
