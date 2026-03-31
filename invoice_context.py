import json


def construir_contexto_facturas(resultados, limit=25):
    facturas = []

    for comprobante in resultados[:limit]:
        detalle = comprobante.get("detalle") or comprobante.get("detalles") or []
        items = []

        if isinstance(detalle, list):
            for item in detalle[:5]:
                items.append(
                    {
                        "descripcion": item.get("descripcion")
                        or item.get("producto")
                        or item.get("nombre"),
                        "cantidad": item.get("cantidad"),
                        "total": item.get("total"),
                    }
                )

        facturas.append(
            {
                "tipo": comprobante.get("tipoComprobante")
                or comprobante.get("tipo_comprobante"),
                "serie": comprobante.get("serie"),
                "numero": comprobante.get("numero"),
                "fecha_emision": comprobante.get("fechaEmision")
                or comprobante.get("fecha_emision"),
                "cliente": comprobante.get("razonSocial")
                or comprobante.get("cliente")
                or comprobante.get("nombre_cliente"),
                "vendedor": comprobante.get("vendedor")
                or comprobante.get("asignado"),
                "moneda": comprobante.get("moneda"),
                "total": comprobante.get("total"),
                "estado": comprobante.get("estado"),
                "items": items,
            }
        )

    return json.dumps(facturas, ensure_ascii=False, indent=2)
