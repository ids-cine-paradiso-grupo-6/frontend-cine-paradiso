def validar_compra_form(data):
    if not isinstance(data, dict):
        raise ValueError("El cuerpo debe ser un JSON")

    id_funcion = data.get("id_funcion")
    if isinstance(id_funcion, bool) or not isinstance(id_funcion, int) or id_funcion <= 0:
        raise ValueError("Falta la función o es inválida")

    butacas = data.get("butacas")
    if not isinstance(butacas, list) or len(butacas) == 0:
        raise ValueError("Tenés que seleccionar al menos una butaca")

    butacas_limpias = []
    for b in butacas:
        if isinstance(b, bool) or not isinstance(b, int) or b <= 0:
            raise ValueError("Las butacas deben ser enteros positivos")
        butacas_limpias.append(b)
    if len(set(butacas_limpias)) != len(butacas_limpias):
        raise ValueError("Hay butacas repetidas")

    servicios = data.get("servicios", [])
    if not isinstance(servicios, list):
        raise ValueError("Los servicios deben ser una lista")

    servicios_limpios = []
    for s in servicios:
        if not isinstance(s, dict):
            raise ValueError("Cada servicio debe ser un objeto")
        id_servicio = s.get("id_servicio")
        cantidad = s.get("cantidad")
        if isinstance(id_servicio, bool) or not isinstance(id_servicio, int) or id_servicio <= 0:
            raise ValueError("El servicio tiene un id inválido")
        if isinstance(cantidad, bool) or not isinstance(cantidad, int) or cantidad <= 0:
            raise ValueError("La cantidad del servicio debe ser positiva")
        servicios_limpios.append({"id_servicio": id_servicio, "cantidad": cantidad})

    return {
        "id_funcion": id_funcion,
        "butacas": butacas_limpias,
        "servicios": servicios_limpios,
    }


def validar_cancelacion_form(data):
    if not isinstance(data, dict):
        raise ValueError("El cuerpo debe ser un JSON")
    estado = data.get("estado")
    if estado != "cancelada":
        raise ValueError("Solo se permite cancelar")
    return "cancelada"


def validar_datos_pago_form(funcion_id_raw, butacas_codigos):
    if funcion_id_raw is None or funcion_id_raw == "":
        raise ValueError("Faltan los datos de la función. Volvé a elegir tus butacas.")

    try:
        id_funcion = int(funcion_id_raw)
    except (TypeError, ValueError):
        raise ValueError("El id de la función debe ser un número entero.")

    if id_funcion <= 0:
        raise ValueError("El id de la función debe ser un entero positivo.")

    if not isinstance(butacas_codigos, list) or len(butacas_codigos) == 0:
        raise ValueError("Faltan las butacas. Volvé a elegir tus butacas.")

    butacas_limpias = []
    for codigo in butacas_codigos:
        if not isinstance(codigo, str):
            raise ValueError("Cada butaca debe venir como texto (fila + número).")
        codigo = codigo.strip()
        if len(codigo) < 2:
            raise ValueError(f"El código de butaca '{codigo}' es inválido.")
        butacas_limpias.append(codigo)

    if len(set(butacas_limpias)) != len(butacas_limpias):
        raise ValueError("Hay butacas repetidas.")

    return {"id_funcion": id_funcion, "butacas": butacas_limpias}


def parsear_servicios_json(servicios_json_raw):
    """Parsea el JSON de servicios que viene del form. Devuelve lista limpia
    o [] si está vacío/roto. No levanta excepciones: se considera opcional."""
    import json

    if not servicios_json_raw:
        return []

    try:
        payload = json.loads(servicios_json_raw)
    except (TypeError, ValueError):
        return []

    if not isinstance(payload, list):
        return []

    servicios_limpios = []
    for s in payload:
        if not isinstance(s, dict):
            continue
        id_servicio = s.get("id_servicio")
        cantidad = s.get("cantidad")
        if isinstance(id_servicio, bool) or not isinstance(id_servicio, int) or id_servicio <= 0:
            continue
        if isinstance(cantidad, bool) or not isinstance(cantidad, int) or cantidad <= 0:
            continue
        servicios_limpios.append({"id_servicio": id_servicio, "cantidad": cantidad})

    return servicios_limpios


def resolver_butacas_por_codigos(butacas_backend, butacas_codigos):
    """Recibe la lista de butacas que devuelve el backend y los códigos pedidos
    (ej. 'D4'). Devuelve (ids, faltantes). Si faltantes no está vacío, no se
    puede continuar: hay butacas inexistentes en la función."""
    mapa = {}
    for b in butacas_backend or []:
        fila = str(b.get("fila", "")).strip()
        numero = b.get("numero")
        if fila and numero is not None:
            mapa[f"{fila}{numero}"] = b.get("id")

    ids = []
    faltantes = []
    for codigo in butacas_codigos:
        if codigo in mapa and mapa[codigo]:
            ids.append(mapa[codigo])
        else:
            faltantes.append(codigo)

    return ids, faltantes


def detectar_paso_error_backend(mensaje):
    """Analiza el mensaje de error que devolvió el backend (o el propio
    proceso) y decide a qué paso redirigir:
      - 'butacas'   → ya ocupadas, no existen, no pertenecen a la sala
      - 'servicios' → servicio inexistente / no disponible
      - 'pago'      → cualquier otro error de la creación de la compra
      - 'cartelera' → error base de datos / desconocido
    """
    if not mensaje:
        return "pago"

    texto = str(mensaje).lower()

    marcadores_butacas = [
        "butaca", "ya está ocupada", "ya esta ocupada",
        "no pertenece a la sala", "no existe la butaca",
    ]
    for marcador in marcadores_butacas:
        if marcador in texto:
            return "butacas"

    marcadores_servicios = [
        "servicio", "no está disponible", "no esta disponible",
    ]
    for marcador in marcadores_servicios:
        if marcador in texto:
            return "servicios"

    marcadores_bd = [
        "base de datos", "no se pudo crear la compra",
    ]
    for marcador in marcadores_bd:
        if marcador in texto:
            return "cartelera"

    return "pago"