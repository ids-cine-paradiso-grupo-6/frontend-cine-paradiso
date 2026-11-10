from datetime import date, datetime, timedelta

from src import fechas
from src.constants import CANTIDAD_DIAS_CARTELERA, DIAS_CORTOS, MESES_CORTOS

# armo los 7 dias del calendario: el 0 es hoy, el 1 mañana y asi
def armar_dias(dia_elegido):
    dias = []

    for i in range(CANTIDAD_DIAS_CARTELERA):
        fecha = date.today() + timedelta(days=i)

        dias.append({
            "valor": i,
            "nombre": DIAS_CORTOS[fecha.weekday()],
            "numero": fecha.day,
            "mes": MESES_CORTOS[fecha.month - 1],
            "activo": i == dia_elegido,
        })

    # al primero le pongo HOY en vez del nombre del dia
    dias[0]["nombre"] = "HOY"

    return dias

def es_proxima(pelicula):
    estreno = fechas.leer_fecha(pelicula.get("fecha_estreno"))
    return estreno is not None and estreno.date() > date.today()

def nombres_generos(pelicula):
    nombres = []
    for genero in pelicula.get("generos") or []:
        nombres.append(genero.get("nombre", ""))

    return nombres

def armar_generos(peliculas):
    generos = set()
    for pelicula in peliculas:
        generos.update(nombres_generos(pelicula))

    return sorted(generos)

def armar_duracion(pelicula):
    minutos = pelicula.get("duracion_min")
    if isinstance(minutos, int):
        return f"{minutos // 60}h {minutos % 60}m"

    return ""

def armar_detalle(pelicula):
    partes = []

    generos = nombres_generos(pelicula)
    if generos:
        partes.append(" · ".join(generos))

    duracion = armar_duracion(pelicula)
    if duracion:
        partes.append(duracion)

    return " • ".join(partes)

# las funciones de la peli que todavia no pasaron y entran en el calendario, ordenadas
def armar_funciones_pelicula(funciones, pelicula_id):
    ahora = datetime.now()
    limite = date.today() + timedelta(days=CANTIDAD_DIAS_CARTELERA)
    resultado = []

    for funcion in funciones:
        if funcion.get("pelicula_id") != pelicula_id:
            continue

        fecha_hora = fechas.leer_fecha(funcion.get("fecha_hora"))
        if fecha_hora is None or fecha_hora < ahora or fecha_hora.date() >= limite:
            continue

        resultado.append({
            "id": funcion.get("id"),
            "fecha_hora": fecha_hora,
            "hora": fecha_hora.strftime("%H:%M"),
        })

    resultado.sort(key=lambda funcion: funcion["fecha_hora"])

    return resultado

def armar_horarios(funciones_pelicula, fecha):
    horarios = []
    for funcion in funciones_pelicula:
        if funcion["fecha_hora"].date() == fecha:
            horarios.append(funcion)

    return horarios

def armar_tarjeta(pelicula, funciones, fecha):
    clasificacion = pelicula.get("clasificacion") or ""
    funciones_pelicula = armar_funciones_pelicula(funciones, pelicula.get("id"))

    return {
        "id": pelicula.get("id"),
        "titulo": pelicula.get("titulo"),
        "poster_url": pelicula.get("poster_url"),
        "clasificacion": clasificacion,
        "es_atp": clasificacion.upper() == "ATP",
        "detalle": armar_detalle(pelicula),
        "horarios": armar_horarios(funciones_pelicula, fecha),
    }

# separo en cartel y proximos estrenos y filtro por genero si eligieron uno
def armar_cartelera(peliculas, funciones, fecha, genero):
    en_cartel = []
    proximas = []

    for pelicula in peliculas:
        if genero and genero not in nombres_generos(pelicula):
            continue

        tarjeta = armar_tarjeta(pelicula, funciones, fecha)

        if es_proxima(pelicula):
            proximas.append((fechas.leer_fecha(pelicula.get("fecha_estreno")), tarjeta))
        else:
            en_cartel.append(tarjeta)

    # los proximos los ordeno por fecha de estreno, el que sale antes primero
    proximas.sort(key=lambda par: par[0])
    proximas = [tarjeta for _, tarjeta in proximas]

    numerar(en_cartel)
    numerar(proximas)

    return en_cartel, proximas

# el numerito 01, 02... que va en cada tarjeta
def numerar(tarjetas):
    for i, tarjeta in enumerate(tarjetas, start=1):
        tarjeta["numero"] = f"{i:02d}"
