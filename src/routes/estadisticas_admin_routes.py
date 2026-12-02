from flask import Blueprint, flash, redirect, render_template, send_file, session, url_for

from src import fechas
from src.routes.pdf_reporte import generar_pdf_estadisticas
from src.services.estadisticas_admin_service import obtener_estadisticas
from src.utils import a_numero, formatear_numero, sacar_mensaje, sesion_vencida, validar_admin

estadisticas_admin_bp = Blueprint("estadisticas", __name__)

def armar_saludo(nombre_completo):
    hora = fechas.hora_actual_argentina().hour

    if hora < 12:
        saludo = "Buenos días"
    elif hora < 20:
        saludo = "Buenas tardes"
    else:
        saludo = "Buenas noches"

    if nombre_completo.strip() == "":
        return f"{saludo}."

    return f"{saludo}, {nombre_completo.split()[0]}."

def armar_periodo(estadisticas):
    rango = estadisticas.get("rango") or {}

    desde = fechas.para_mostrar_fecha(rango.get("desde"))
    hasta = fechas.para_mostrar_fecha(rango.get("hasta"))

    if desde == "" or hasta == "":
        return "Últimos 30 días"

    return f"Últimos 30 días ({desde} - {hasta})"

def armar_tarjetas(estadisticas):
    resumen = estadisticas.get("resumen") or {}
    cancelaciones = estadisticas.get("cancelaciones") or {}

    ventas = a_numero(resumen.get("ventas_totales"))
    ocupacion = a_numero(estadisticas.get("ocupacion_promedio_pct"))
    entradas = a_numero(resumen.get("entradas_vendidas"))
    cantidad_cancelaciones = a_numero(cancelaciones.get("total_cancelaciones"))
    monto_cancelado = a_numero(cancelaciones.get("monto_cancelado"))

    return [
        {
            "titulo": "Ventas totales",
            "valor": f"${formatear_numero(ventas)}",
            "detalle": "",
        },
        {
            "titulo": "Ocupación promedio",
            "valor": f"{formatear_numero(ocupacion, 1)}%",
            "detalle": "",
        },
        {
            "titulo": "Entradas vendidas",
            "valor": formatear_numero(entradas),
            "detalle": "",
        },
        {
            "titulo": "Cancelaciones",
            "valor": formatear_numero(cantidad_cancelaciones),
            "detalle": f"${formatear_numero(monto_cancelado)} cancelados",
        },
    ]

def armar_generos(estadisticas):
    colores = ["#d7a94b", "#f03d37", "#4285f4", "#6b6b75", "#37a76e"]
    filas = estadisticas.get("ventas_por_genero") or []

    total = 0
    for fila in filas:
        total = total + a_numero(fila.get("entradas_vendidas"))

    generos = []
    for posicion, fila in enumerate(filas):
        entradas = a_numero(fila.get("entradas_vendidas"))

        if total > 0:
            porcentaje = entradas * 100 / total
        else:
            porcentaje = 0

        color = colores[posicion % len(colores)]

        generos.append({
            "nombre": fila.get("genero"),
            "entradas": entradas,
            "porcentaje": formatear_numero(porcentaje),
            "color": color,
        })

    return generos

def armar_top_cartelera(estadisticas):
    filas = estadisticas.get("peliculas_mejor_rendimiento") or []

    top = []
    for posicion, fila in enumerate(filas[:5], start=1):
        entradas = a_numero(fila.get("entradas_vendidas"))
        ocupacion = a_numero(fila.get("ocupacion_pct"))

        top.append({
            "posicion": f"{posicion:02d}",
            "titulo": fila.get("pelicula"),
            "detalle": f"{formatear_numero(entradas)} entradas",
            "ocupacion": f"{formatear_numero(ocupacion)}%",
        })

    return top

def armar_ocupacion_por_pelicula(estadisticas):
    filas = estadisticas.get("ocupacion_por_pelicula") or []

    ocupacion = []
    for fila in filas:
        porcentaje = a_numero(fila.get("ocupacion_pct"))

        ocupacion.append({
            "titulo": fila.get("pelicula"),
            "funciones": formatear_numero(a_numero(fila.get("funciones"))),
            "entradas": formatear_numero(a_numero(fila.get("entradas_vendidas"))),
            "butacas": formatear_numero(a_numero(fila.get("butacas_ofertadas"))),
            "porcentaje": f"{formatear_numero(porcentaje, 1)}%",
        })

    return ocupacion

def armar_ocupacion_por_funcion(estadisticas):
    # El backend las manda de la más nueva a la más vieja: se muestran las últimas 10
    filas = estadisticas.get("ocupacion_por_funcion") or []

    ocupacion = []
    for fila in filas[:10]:
        porcentaje = a_numero(fila.get("ocupacion_pct"))

        ocupacion.append({
            "titulo": fila.get("pelicula"),
            "sala": fila.get("sala"),
            "fecha_hora": fechas.para_mostrar(fila.get("fecha_hora")),
            "entradas": formatear_numero(a_numero(fila.get("butacas_vendidas"))),
            "butacas": formatear_numero(a_numero(fila.get("butacas_totales"))),
            "porcentaje": f"{formatear_numero(porcentaje, 1)}%",
        })

    return ocupacion

def armar_datos_graficos(estadisticas, generos):
    ventas_por_dia = estadisticas.get("ventas_por_dia") or []
    franjas = estadisticas.get("franjas_horarias") or []

    etiquetas_ventas = []
    valores_ventas = []
    for fila in ventas_por_dia:
        etiquetas_ventas.append(fechas.para_mostrar_dia_mes(fila.get("fecha")))
        valores_ventas.append(a_numero(fila.get("ventas_totales")))

    etiquetas_generos = []
    valores_generos = []
    colores_generos = []
    for genero in generos:
        etiquetas_generos.append(genero["nombre"])
        valores_generos.append(genero["entradas"])
        colores_generos.append(genero["color"])

    etiquetas_franjas = []
    valores_franjas = []
    for fila in franjas:
        etiquetas_franjas.append(str(fila.get("franja") or "").capitalize())
        valores_franjas.append(a_numero(fila.get("entradas_vendidas")))

    return {
        "ventas_por_dia": {
            "etiquetas": etiquetas_ventas,
            "valores": valores_ventas,
        },
        "generos": {
            "etiquetas": etiquetas_generos,
            "valores": valores_generos,
            "colores": colores_generos,
        },
        "franjas": {
            "etiquetas": etiquetas_franjas,
            "valores": valores_franjas,
        },
    }

@estadisticas_admin_bp.route("/admin", strict_slashes=False)
def dashboard():
    acceso = validar_admin()
    if acceso:
        return acceso

    usuario = session.get("usuario") or {}
    titulo = armar_saludo(usuario.get("nombre_completo", ""))
    etiqueta_superior = fechas.texto_de_hoy()
    subtitulo = "Este es el pulso de Cine Paradiso."

    estadisticas, status = obtener_estadisticas(session["token"])
    if status == 401:
        return sesion_vencida()

    if status >= 400:
        flash(sacar_mensaje(estadisticas, status), "danger")
        return render_template(
            "admin/dashboard.html",
            titulo=titulo, etiqueta_superior=etiqueta_superior, subtitulo=subtitulo, hay_datos=False,
        ), status

    generos = armar_generos(estadisticas)
    resumen = estadisticas.get("resumen") or {}

    return render_template(
        "admin/dashboard.html",
        titulo=titulo,
        etiqueta_superior=etiqueta_superior,
        subtitulo=subtitulo,
        hay_datos=True,
        periodo=armar_periodo(estadisticas),
        tarjetas=armar_tarjetas(estadisticas),
        total_ventas=f"${formatear_numero(a_numero(resumen.get('ventas_totales')))}",
        generos=generos,
        top_cartelera=armar_top_cartelera(estadisticas),
        ocupacion_por_pelicula=armar_ocupacion_por_pelicula(estadisticas),
        ocupacion_por_funcion=armar_ocupacion_por_funcion(estadisticas),
        datos_graficos=armar_datos_graficos(estadisticas, generos),
    )

@estadisticas_admin_bp.route("/admin/estadisticas/pdf")
def descargar_reporte_pdf():
    acceso = validar_admin()
    if acceso:
        return acceso

    estadisticas, status = obtener_estadisticas(session["token"])
    if status == 401:
        return sesion_vencida()

    if status >= 400:
        flash(sacar_mensaje(estadisticas, status), "danger")
        return redirect(url_for("estadisticas.dashboard"))

    periodo = armar_periodo(estadisticas)
    pdf_buffer = generar_pdf_estadisticas(estadisticas, periodo)
    fecha_de_hoy = fechas.hora_actual_argentina().strftime("%Y%m%d")
    nombre_archivo = f"reporte_ventas_cine_paradiso_{fecha_de_hoy}.pdf"

    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=nombre_archivo,
    )
