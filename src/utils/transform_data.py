__all__ = [
    "build_retenciones_payload",
    "formato_moneda_ar",
    "parse_moneda_ar",
]

from typing import Any

import pandas as pd


# --------------------------------------------------
def build_retenciones_payload(data: dict) -> dict:
    # Mapeo de campos del objeto a códigos contables de ICARO
    mapeo_codigos = {
        "iibb": "110",
        "sellos": "111",
        "gcias": "113",
        "suss": "114",
        "lp": "112",
        "invico": "337",
    }

    payload_items = []

    for campo, codigo in mapeo_codigos.items():
        # Obtenemos el valor, si no existe o no es numérico usamos 0
        valor = data.get(campo, 0)

        # Filtro: Solo agregamos si es mayor a 0
        if valor > 0:
            payload_items.append(
                {
                    "codigo": codigo,
                    "importe": round(float(valor), 2),  # Aseguramos 2 decimales
                }
            )

    return {"retenciones": payload_items}


# --------------------------------------------------
def formato_moneda_ar(valor):
    # Formato inicial: 1,234.56 -> X para no solapar reemplazos
    return f"$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


# --------------------------------------------------
def parse_moneda_ar(valor: Any) -> float:
    """
    Convierte un importe con formato argentino a ``float``.

    Inverso de :func:`formato_moneda_ar`: acepta tanto el valor
    numerico crudo como la cadena ya formateada (``"$ 1.234,56"``).

    Args:
        valor: Importe numerico o cadena con formato AR/US.

    Returns:
        El importe como ``float``. ``0.0`` si el valor es nulo o no
        numerico (best-effort, igual que ``_parse_moneda`` de
        ``services/process_df.py``: no interrumpe al caller).
    """
    if valor is None or pd.isna(valor):
        return 0.0
    if isinstance(valor, str):
        texto: str = valor.strip().replace("$", "").replace(" ", "")
        if texto == "" or texto.lower() in ("nan", "-"):
            return 0.0
        if "," in texto and "." in texto:
            # El ultimo separador es el decimal: "1.234,56" (AR)
            # o "1,234.56" (US).
            if texto.rfind(",") > texto.rfind("."):
                texto = texto.replace(".", "").replace(",", ".")
            else:
                texto = texto.replace(",", "")
        elif "," in texto:
            # Sin punto: la coma es el separador decimal ("1234,56").
            texto = texto.replace(",", ".")
        elif texto.count(".") > 1:
            # Varios puntos: todos son de miles ("1.234.567").
            texto = texto.replace(".", "")
        elif texto.count(".") == 1:
            parte_entera, _, parte_decimal = texto.partition(".")
            if len(parte_decimal) > 3:
                # Un solo punto con 4+ digitos post-decimales: no es
                # separador decimal (ej. "1.234.5678"); se tratan miles.
                texto = parte_entera + parte_decimal
        try:
            return float(texto)
        except ValueError:
            return 0.0
    try:
        return float(valor)
    except (TypeError, ValueError):
        return 0.0
