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