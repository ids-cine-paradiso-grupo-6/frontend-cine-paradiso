import re

PATRON_BUTACA = re.compile(r"^[A-Z]+\d+$")

def validar_seleccion_butacas(form):
    errores = []
    codigos = [c.strip().upper() for c in form.getlist("butacas") if c.strip()]

    if not codigos:
        errores.append("Tenés que seleccionar al menos una butaca para continuar.")
        return [], errores

    if len(codigos) > 6:
        errores.append("Podés seleccionar un máximo de 6 butacas por compra.")
        return [], errores

    for cod in codigos:
        if not PATRON_BUTACA.match(cod):
            errores.append(f"El código de butaca «{cod}» no es válido.")
            return [], errores

    return codigos, errores
