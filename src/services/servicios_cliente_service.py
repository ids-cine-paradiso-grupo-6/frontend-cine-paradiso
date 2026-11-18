from src.services import api_client
from src.utils import formatear_numero

MAPA_CATEGORIAS = {
    "comida": "snacks",
    "bebida": "bebidas",
    "estacionamiento": "estacionamiento",
    "vip": "vip",
    "otro": "combos",
    "combos": "combos",
    "snacks": "snacks",
    "bebidas": "bebidas",
}

def obtener_servicios_disponibles(token=None):
    servicios, status = api_client.get_lista("/servicios", token=token)
    if status >= 400:
        return servicios, status

    resultado = []
    for s in servicios:
        if not s.get("disponible", True):
            continue

        tipo_raw = str(s.get("tipo") or "otro").lower()
        nombre = str(s.get("nombre") or "")
        categoria = "combos" if "combo" in nombre.lower() else MAPA_CATEGORIAS.get(tipo_raw, "combos")
        precio_num = float(s.get("precio") or 0)

        item = dict(s)
        item["categoria_tab"] = categoria
        item["precio"] = int(round(precio_num))
        item["precio_unitario"] = precio_num
        item["precio_fmt"] = formatear_numero(precio_num)
        resultado.append(item)

    return resultado, status
