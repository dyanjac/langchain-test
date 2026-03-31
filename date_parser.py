import calendar
import re
from datetime import datetime


MESES = {
    "enero": 1,
    "febrero": 2,
    "marzo": 3,
    "abril": 4,
    "mayo": 5,
    "junio": 6,
    "julio": 7,
    "agosto": 8,
    "septiembre": 9,
    "octubre": 10,
    "noviembre": 11,
    "diciembre": 12,
}


def get_month_range(year, month):
    last_day = calendar.monthrange(year, month)[1]
    return f"{year}-{month:02d}-01", f"{year}-{month:02d}-{last_day}"


def interpretar_fecha(texto):
    texto = texto.lower()
    year = datetime.now().year

    for inicio, inicio_mes in MESES.items():
        for fin, fin_mes in MESES.items():
            patron = rf"{inicio}\s+(a|hasta)\s+{fin}"
            if re.search(patron, texto):
                if inicio_mes > fin_mes:
                    inicio_mes, fin_mes = fin_mes, inicio_mes

                fecha_inicio = f"{year}-{inicio_mes:02d}-01"
                last_day = calendar.monthrange(year, fin_mes)[1]
                fecha_fin = f"{year}-{fin_mes:02d}-{last_day}"
                return fecha_inicio, fecha_fin

    for mes, numero in MESES.items():
        if re.search(rf"\b{mes}\b", texto):
            return get_month_range(year, numero)

    if "hoy" in texto:
        today = datetime.now().strftime("%Y-%m-%d")
        return today, today

    return None, None
