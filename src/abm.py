from functools import partial

from flask import flash, redirect, render_template, request, session

from src.utils import buscar_por_id, filtrar_items, sacar_mensaje, sesion_vencida, validar_admin

def texto_de(config):
    return config["articulo"] + " " + config["nombre_singular"]

def texto_del(config):
    if config["articulo"] == "el":
        return "del " + config["nombre_singular"]

    return "de " + texto_de(config)

def buscar_item(config, id, token):
    if config.get("obtener_uno"):
        return config["obtener_uno"](id, token)

    items, status = config["obtener_lista"](token)
    if status >= 400:
        return items, status

    item = buscar_por_id(items, id)
    if item is None:
        return {"error": "No se encontró el registro."}, 404

    return item, 200

def leer_valores_del_form(config, form):
    if config.get("valores_desde_form"):
        return config["valores_desde_form"](form)

    return form.to_dict()

def mostrar_formulario(config, titulo, valores, estado=200):
    campos, error, status = config["armar_campos"](session["token"])
    if status == 401:
        return sesion_vencida()

    if status >= 400:
        flash(sacar_mensaje(error, status), "danger")
        return redirect(config["ruta"])

    return render_template(
        "admin/formulario.html",
        titulo=titulo,
        eyebrow=config["eyebrow_form"],
        ruta=config["ruta"],
        campos=campos,
        valores=valores,
    ), estado

def armar_filas(config, items):
    filas = []
    for item in items:
        filas.append({
            "id": item.get("id"),
            "nombre": item.get(config["campo_nombre"]),
            "celdas": config["armar_celdas"](item),
        })

    return filas

def listar_entidad(config):
    acceso = validar_admin()
    if acceso:
        return acceso

    texto_busqueda = request.args.get("q", "").strip()

    estado = 200
    items, status = config["obtener_lista"](session["token"])
    if status == 401:
        return sesion_vencida()

    if status >= 400:
        flash(sacar_mensaje(items, status), "danger")
        items = []
        estado = 502

    items = filtrar_items(items, texto_busqueda, config["campos_busqueda"])

    return render_template(
        "admin/lista.html",
        titulo=config["titulo"],
        subtitulo=config["subtitulo"],
        eyebrow=config["eyebrow"],
        ruta=config["ruta"],
        nombre_singular=config["nombre_singular"],
        texto_nuevo=config["texto_nuevo"],
        articulo=config["articulo"],
        texto_eliminar=config["texto_eliminar"],
        pestanas=config.get("pestanas"),
        columnas=config["columnas"],
        filas=armar_filas(config, items),
        q=texto_busqueda,
    ), estado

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

def nueva_entidad(config):
    acceso = validar_admin()
    if acceso:
        return acceso

    titulo = config["texto_nuevo"]

    if request.method == "GET":
        return mostrar_formulario(config, titulo, config["valores_nuevo"])

    mensaje_ok = f"Se creó {texto_de(config)} correctamente."

    return procesar_formulario(config, titulo, config["crear"], mensaje_ok, crear=True)

def editar_entidad(config, id):
    acceso = validar_admin()
    if acceso:
        return acceso

    titulo = "Editar " + config["nombre_singular"]

    if request.method == "GET":
        item, status = buscar_item(config, id, session["token"])
        if status == 401:
            return sesion_vencida()

        if status == 404:
            flash(f"No se encontró {texto_de(config)}.", "warning")
            return redirect(config["ruta"])

        if status >= 400:
            flash(sacar_mensaje(item, status), "danger")
            return redirect(config["ruta"])

        valores = item
        if config.get("valores_desde_item"):
            valores = config["valores_desde_item"](item)

        return mostrar_formulario(config, titulo, valores)

    guardar = partial(config["modificar"], id)
    mensaje_ok = f"Se guardaron los cambios {texto_del(config)}."

    return procesar_formulario(config, titulo, guardar, mensaje_ok)

def eliminar_entidad(config, id):
    acceso = validar_admin()
    if acceso:
        return acceso

    resultado, status = config["eliminar"](id, session["token"])
    if status == 401:
        return sesion_vencida()

    if status >= 400:
        mensaje = sacar_mensaje(resultado, status)

        if status == 409 and config.get("ayuda_al_eliminar"):
            mensaje = mensaje + " " + config["ayuda_al_eliminar"]

        flash(mensaje, "danger")
        return redirect(config["ruta"])

    flash(config["mensaje_eliminado"], "success")

    return redirect(config["ruta"])

def registrar_rutas(blueprint, config):
    ruta = config["ruta"]
    plural = config["plural"]

    blueprint.add_url_rule(ruta, "listar_" + plural, partial(listar_entidad, config))

    blueprint.add_url_rule(
        ruta + "/nuevo", "nueva_" + plural, partial(nueva_entidad, config), methods=["GET", "POST"]
    )

    blueprint.add_url_rule(
        ruta + "/<int:id>/editar", "editar_" + plural, partial(editar_entidad, config), methods=["GET", "POST"]
    )

    if config["texto_eliminar"]:
        blueprint.add_url_rule(
            ruta + "/<int:id>/eliminar", "eliminar_" + plural, partial(eliminar_entidad, config), methods=["POST"]
        )