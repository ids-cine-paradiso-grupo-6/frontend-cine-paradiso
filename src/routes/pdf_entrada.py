import io
import qrcode
from fpdf import FPDF
from src import fechas

def _generar_qr_buffer(texto_qr: str) -> io.BytesIO:
    qr = qrcode.QRCode(version=1, box_size=8, border=2)
    qr.add_data(texto_qr)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


def generar_pdf_compra(compra: dict) -> io.BytesIO:
    funcion = compra.get("funcion") or {}
    entradas = compra.get("entradas") or []
    servicios = compra.get("servicios") or []

    pelicula = funcion.get("titulo_pelicula") or "Película"
    complejo = funcion.get("nombre_local") or "Cine Paradiso"
    sala = funcion.get("nombre_sala") or "-"
    dt_funcion = fechas.leer_fecha(funcion.get("fecha_hora"))
    fecha = dt_funcion.strftime("%d/%m/%Y") if dt_funcion else "-"
    hora = dt_funcion.strftime("%H:%M") if dt_funcion else "-"

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Encabezado
    pdf.set_fill_color(20, 20, 20)
    pdf.rect(0, 0, 210, 32, style="F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_xy(15, 10)
    pdf.cell(0, 10, "CINE PARADISO - COMPROBANTE DE ENTRADA")

    # Compra cancelada/anulada
    if (compra.get("estado") or "").lower() == "cancelada":
        pdf.set_fill_color(220, 38, 38)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_xy(15, 33.5)
        pdf.cell(180, 6.5, "COMPRA CANCELADA / ANULADA - QR SIN VALIDEZ", align="C", fill=True)

    # Datos de la función
    pdf.set_text_color(30, 30, 30)
    pdf.set_xy(15, 42)
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 8, str(pelicula), ln=True)

    pdf.set_font("Helvetica", "", 11)
    pdf.set_x(15)
    pdf.cell(0, 7, f"Complejo: {complejo}   |   Sala: {sala}", ln=True)
    pdf.set_x(15)
    pdf.cell(0, 7, f"Fecha: {fecha}   |   Horario: {hora}", ln=True)
    pdf.set_x(15)
    pdf.cell(0, 7, f"Reserva N°: #{compra.get('id')}   |   Total abonado: ${compra.get('total', 0)}", ln=True)

    pdf.ln(5)
    pdf.set_draw_color(200, 200, 200)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(6)

    # Butacas y códigos QR
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_x(15)
    pdf.cell(0, 8, "Entradas / Butacas:", ln=True)
    pdf.ln(2)

    for ent in entradas:
        butaca = f"Fila {ent.get('fila')} - Asiento {ent.get('numero')}"
        codigo = ent.get("qr_codigo") or f"CP-{compra.get('id')}-{ent.get('id')}"
        qr_buf = _generar_qr_buffer(codigo)

        y_inicio = pdf.get_y()
        pdf.image(qr_buf, x=15, y=y_inicio, w=32, h=32)

        pdf.set_xy(52, y_inicio + 6)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 7, butaca, ln=True)

        pdf.set_x(52)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 6, f"Código de acceso: {codigo}", ln=True)

        pdf.set_y(y_inicio + 36)

    # Servicios adicionales (si compró pochoclos/combos)
    if servicios:
        pdf.ln(3)
        pdf.line(15, pdf.get_y(), 195, pdf.get_y())
        pdf.ln(6)
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_x(15)
        pdf.cell(0, 8, "Servicios / Candy Bar:", ln=True)
        pdf.set_font("Helvetica", "", 11)
        for srv in servicios:
            pdf.set_x(15)
            linea = f"- {srv.get('nombre')} x{srv.get('cantidad')}  (${srv.get('subtotal')})"
            pdf.cell(0, 7, linea, ln=True)

    salida = io.BytesIO()
    pdf.output(salida)
    salida.seek(0)
    return salida
