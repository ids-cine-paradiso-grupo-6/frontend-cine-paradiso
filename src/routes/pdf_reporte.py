import io
from fpdf import FPDF
from src import fechas
from src.utils import a_numero, formatear_numero


def _limpiar_texto(valor) -> str:
    texto = str(valor or "").replace("—", "-").replace("–", "-")
    return texto.encode("latin-1", "replace").decode("latin-1")


def _dibujar_titulo_seccion(pdf: FPDF, titulo: str):
    if pdf.get_y() > 250:
        pdf.add_page()
    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(20, 20, 20)
    pdf.set_x(15)
    pdf.cell(0, 8, _limpiar_texto(titulo), ln=True)
    pdf.set_draw_color(215, 169, 75)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(3)


def generar_pdf_estadisticas(estadisticas: dict, periodo: str) -> io.BytesIO:
    resumen = estadisticas.get("resumen") or {}
    cancelaciones = estadisticas.get("cancelaciones") or {}
    peliculas = estadisticas.get("peliculas_mejor_rendimiento") or []
    ventas_funcion = (
        estadisticas.get("ventas_por_funcion")
        or estadisticas.get("ocupacion_por_funcion")
        or []
    )
    franjas = estadisticas.get("franjas_horarias") or []
    generos = estadisticas.get("ventas_por_genero") or []

    ventas_totales = "$" + formatear_numero(a_numero(resumen.get("ventas_totales")))
    entradas_vendidas = formatear_numero(a_numero(resumen.get("entradas_vendidas")))
    ocupacion_prom = formatear_numero(a_numero(estadisticas.get("ocupacion_promedio_pct")), 1) + "%"
    total_cancel = formatear_numero(a_numero(cancelaciones.get("total_cancelaciones")))
    monto_cancel = "$" + formatear_numero(a_numero(cancelaciones.get("monto_cancelado")))
    generado_el = fechas.hora_actual_argentina().strftime("%d/%m/%Y %H:%M")

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Encabezado oscuro
    pdf.set_fill_color(20, 20, 20)
    pdf.rect(0, 0, 210, 34, style="F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_xy(15, 9)
    pdf.cell(0, 8, _limpiar_texto("CINE PARADISO - REPORTE DE VENTAS Y RENDIMIENTO"), ln=True)

    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(215, 169, 75)
    pdf.set_x(15)
    pdf.cell(0, 6, _limpiar_texto(f"Período: {periodo}   |   Generado: {generado_el}"), ln=True)

    pdf.set_y(40)

    # Resumen Ejecutivo
    _dibujar_titulo_seccion(pdf, "1. Resumen General")

    kpis = [
        ("Ventas totales", ventas_totales),
        ("Entradas vendidas", entradas_vendidas),
        ("Ocupación promedio", ocupacion_prom),
        ("Cancelaciones", f"{total_cancel} ({monto_cancel})"),
    ]

    pdf.set_font("Helvetica", "", 10)
    for etiqueta, valor in kpis:
        pdf.set_x(15)
        pdf.set_fill_color(245, 245, 245)
        pdf.set_text_color(80, 80, 80)
        pdf.cell(90, 8, _limpiar_texto(f"  {etiqueta}"), border=1, fill=True)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(20, 20, 20)
        pdf.cell(90, 8, _limpiar_texto(f"  {valor}"), border=1, ln=True)
        pdf.set_font("Helvetica", "", 10)

    # Películas más vistas
    _dibujar_titulo_seccion(pdf, "2. Películas Más Vistas / Mejor Rendimiento")

    if peliculas:
        pdf.set_fill_color(30, 30, 30)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_x(15)
        pdf.cell(15, 8, "#", border=1, align="C", fill=True)
        pdf.cell(95, 8, _limpiar_texto("Película"), border=1, fill=True)
        pdf.cell(35, 8, "Entradas", border=1, align="R", fill=True)
        pdf.cell(35, 8, _limpiar_texto("Ocupación"), border=1, align="R", fill=True, ln=True)

        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(30, 30, 30)
        for idx, fila in enumerate(peliculas, start=1):
            titulo_peli = _limpiar_texto(fila.get("pelicula") or "-")
            entradas = formatear_numero(a_numero(fila.get("entradas_vendidas")))
            ocupacion = formatear_numero(a_numero(fila.get("ocupacion_pct")), 1) + "%"

            pdf.set_x(15)
            pdf.cell(15, 7, f"{idx:02d}", border=1, align="C")
            pdf.cell(95, 7, titulo_peli[:48], border=1)
            pdf.cell(35, 7, entradas, border=1, align="R")
            pdf.cell(35, 7, ocupacion, border=1, align="R", ln=True)
    else:
        pdf.set_font("Helvetica", "I", 10)
        pdf.set_text_color(100, 100, 100)
        pdf.set_x(15)
        pdf.cell(0, 7, _limpiar_texto("Sin ventas registradas por película en el período."), ln=True)

    # Ventas por función y por franja horaria
    _dibujar_titulo_seccion(pdf, "3. Ventas por Función y Franja Horaria")

    if ventas_funcion:
        pdf.set_fill_color(30, 30, 30)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_x(15)
        pdf.cell(85, 8, _limpiar_texto("Función / Película"), border=1, fill=True)
        pdf.cell(45, 8, "Sala / Horario", border=1, fill=True)
        pdf.cell(22, 8, "Entradas", border=1, align="R", fill=True)
        pdf.cell(28, 8, "Recaudado", border=1, align="R", fill=True, ln=True)

        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(30, 30, 30)
        for fila in ventas_funcion:
            nombre = _limpiar_texto(fila.get("pelicula") or fila.get("funcion") or "-")
            detalle_sala = _limpiar_texto(fila.get("horario") or fila.get("sala") or "-")
            entradas = formatear_numero(a_numero(fila.get("entradas_vendidas")))
            total_f = "$" + formatear_numero(a_numero(fila.get("ventas_totales") or fila.get("recaudacion")))

            pdf.set_x(15)
            pdf.cell(85, 7, nombre[:42], border=1)
            pdf.cell(45, 7, detalle_sala[:22], border=1)
            pdf.cell(22, 7, entradas, border=1, align="R")
            pdf.cell(28, 7, total_f, border=1, align="R", ln=True)
        pdf.ln(3)

    if franjas:
        pdf.set_fill_color(30, 30, 30)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_x(15)
        pdf.cell(120, 8, "Franja Horaria", border=1, fill=True)
        pdf.cell(60, 8, "Entradas Vendidas", border=1, align="R", fill=True, ln=True)

        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(30, 30, 30)
        for fila in franjas:
            franja = _limpiar_texto(str(fila.get("franja") or "-").capitalize())
            entradas = formatear_numero(a_numero(fila.get("entradas_vendidas")))
            pdf.set_x(15)
            pdf.cell(120, 7, franja, border=1)
            pdf.cell(60, 7, entradas, border=1, align="R", ln=True)
    elif not ventas_funcion:
        pdf.set_font("Helvetica", "I", 10)
        pdf.set_text_color(100, 100, 100)
        pdf.set_x(15)
        pdf.cell(0, 7, _limpiar_texto("Sin datos de funciones o franjas horarias en el período."), ln=True)

    # Distribución por género
    if generos:
        _dibujar_titulo_seccion(pdf, "4. Ventas por Género Cinematográfico")
        pdf.set_fill_color(30, 30, 30)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_x(15)
        pdf.cell(120, 8, _limpiar_texto("Género"), border=1, fill=True)
        pdf.cell(60, 8, "Entradas Vendidas", border=1, align="R", fill=True, ln=True)

        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(30, 30, 30)
        for fila in generos:
            genero = _limpiar_texto(fila.get("genero") or "-")
            entradas = formatear_numero(a_numero(fila.get("entradas_vendidas")))
            pdf.set_x(15)
            pdf.cell(120, 7, genero, border=1)
            pdf.cell(60, 7, entradas, border=1, align="R", ln=True)

    salida = io.BytesIO()
    pdf.output(salida)
    salida.seek(0)
    return salida
