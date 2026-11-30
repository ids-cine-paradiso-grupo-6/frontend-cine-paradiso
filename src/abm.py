from functools import partial

from flask import flash, redirect, render_template, request, session

from src.utils import buscar_por_id, filtrar_items, sacar_mensaje, sesion_vencida, validar_admin

def armar_pestanas_funciones_y_salas():
    return [
        {"titulo": "Funciones", "ruta": "/admin/funciones"},
        {"titulo": "Salas", "ruta": "/admin/salas"},
    ]

def articulo_y_nombre(config):
    return f"{config['articulo']} {config['nombre_singular']}"

def de_articulo_y_nombre(config):
    if config["articulo"] == "el":
        return f"del {config['nombre_singular']}"

    return f"de {articulo_y_nombre(config)}"

def buscar_item(config, id_registro, token):
    if config.get("obtener_uno"):
        return config["obtener_uno"](id_registro, token)

    items, status = config["obtener_lista"](token)
    if status >= 400:
        return items, status

    item = buscar_por_id(items, id_registro)
    if item is None:
        return {"error": "No se encontró el registro."}, 404

    return item, 200

def leer_valores_del_form(config, form):
    if config.get("valores_desde_form"):
        return config["valores_desde_form"](form)

    return form.to_dict()

def mostrar_formulario(config, titulo, valores, codigo_http=200):
    campos, error, status = config["armar_campos"](session["token"])
    if status == 401:
        return sesion_vencida()

    if status >= 400:
        flash(sacar_mensaje(error, status), "danger")
        return redirect(config["ruta"])

    return render_template(
        "admin/formulario.html",
        titulo=titulo,
        etiqueta_superior=config.get("eyebrow_form", config["titulo"]),
        ruta=config["ruta"],
        campos=campos,
        valores=valores,
    ), codigo_http

def armar_filas(config, items):
    filas = []
    for item in items:
        filas.append({
            "id": item.get("id"),
            "nombre": item.get(config.get("campo_nombre", "nombre")),
            "celdas": config["armar_celdas"](item),
        })

    return filas

def listar_registros(config):
    acceso = validar_admin()
    if acceso:
        return acceso

    busqueda = request.args.get("busqueda", "").strip()

    codigo_http = 200
    items, status = config["obtener_lista"](session["token"])
    if status == 401:
        return sesion_vencida()

    if status >= 400:
        flash(sacar_mensaje(items, status), "danger")
        items = []
        codigo_http = 502

    items = filtrar_items(items, busqueda, config["campos_busqueda"])

    return render_template(
        "admin/lista.html",
        titulo=config["titulo"],
        subtitulo=config["subtitulo"],
        etiqueta_superior=config.get("eyebrow", "Gestión de contenido"),
        ruta=config["ruta"],
        nombre_singular=config["nombre_singular"],
        texto_nuevo=config["texto_nuevo"],
        articulo=config["articulo"],
        texto_eliminar=config.get("texto_eliminar"),
        pestanas=config.get("pestanas"),
        columnas=config["columnas"],
        filas=armar_filas(config, items),
        busqueda=busqueda,
    ), codigo_http

def procesar_formulario(config, titulo, guardar, mensaje_ok, crear=False):
    validador = config.get("validar_form_nuevo") if crear else None
    if validador is None:
        validador = config["validar_form"]
    datos, errores = validador(request.form)
    valores = leer_valores_del_form(config, request.form)

    if errores:
        for error in errores:
            flash(error, "danger")
        return mostrar_formulario(config, titulo, valores, 400)

    resultado, status = guardar(datos, session["token"])
    if status == 401:
        return sesion_vencida()

    if status >= 400:
        flash(sacar_mensaje(resultado, status), "danger")
        return mostrar_formulario(config, titulo, valores, status)

    flash(mensaje_ok, "success")

    return redirect(config["ruta"])

def crear_registro(config):
    acceso = validar_admin()
    if acceso:
        return acceso

    titulo = config["texto_nuevo"]

    if request.method == "GET":
        return mostrar_formulario(config, titulo, config.get("valores_nuevo", {}))

    mensaje_ok = f"Se creó {articulo_y_nombre(config)} correctamente."

    return procesar_formulario(config, titulo, config["crear"], mensaje_ok, crear=True)

def editar_registro(config, id_registro):
    acceso = validar_admin()
    if acceso:
        return acceso

    titulo = f"Editar {config['nombre_singular']}"

    if request.method == "GET":
        item, status = buscar_item(config, id_registro, session["token"])
        if status == 401:
            return sesion_vencida()

        if status == 404:
            flash(f"No se encontró {articulo_y_nombre(config)}.", "warning")
            return redirect(config["ruta"])

        if status >= 400:
            flash(sacar_mensaje(item, status), "danger")
            return redirect(config["ruta"])

        valores = item
        if config.get("valores_desde_item"):
            valores = config["valores_desde_item"](item)

        return mostrar_formulario(config, titulo, valores)

    guardar = partial(config["modificar"], id_registro)
    mensaje_ok = f"Se guardaron los cambios {de_articulo_y_nombre(config)}."

    return procesar_formulario(config, titulo, guardar, mensaje_ok)

def eliminar_registro(config, id_registro):
    acceso = validar_admin()
    if acceso:
        return acceso

    resultado, status = config["eliminar"](id_registro, session["token"])
    if status == 401:
        return sesion_vencida()

    if status >= 400:
        mensaje = sacar_mensaje(resultado, status)

        if status == 409 and config.get("ayuda_al_eliminar"):
            mensaje = f"{mensaje} {config['ayuda_al_eliminar']}"

        flash(mensaje, "danger")
        return redirect(config["ruta"])

    flash(config["mensaje_eliminado"], "success")

    return redirect(config["ruta"])

def registrar_rutas(blueprint, config):
    ruta = config["ruta"]
    plural = config.get("plural", ruta.split("/")[-1])

    blueprint.add_url_rule(ruta, f"listar_{plural}", partial(listar_registros, config))

    blueprint.add_url_rule(
        f"{ruta}/nuevo", f"nueva_{plural}", partial(crear_registro, config), methods=["GET", "POST"]
    )

    blueprint.add_url_rule(
        f"{ruta}/<int:id_registro>/editar", f"editar_{plural}", partial(editar_registro, config),
        methods=["GET", "POST"],
    )

    if config.get("texto_eliminar"):
        blueprint.add_url_rule(
            f"{ruta}/<int:id_registro>/eliminar", f"eliminar_{plural}", partial(eliminar_registro, config),
            methods=["POST"],
        )