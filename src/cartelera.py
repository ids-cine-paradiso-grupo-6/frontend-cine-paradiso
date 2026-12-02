from datetime import timedelta

from src import fechas
from src.constants import CANTIDAD_DIAS_CARTELERA, DIAS_CORTOS, MESES_CORTOS
from src.utils import a_numero, formatear_numero

TRAILERS_YOUTUBE = {
    # Por imdb_id
    "tt0114709": "v-PJGYDrg70",  # Toy Story
    "tt0133093": "vKQi3bBA1y8",  # Matrix
    "tt0106062": "vKQi3bBA1y8",  # Matrix (variante OMDb)
    "tt0120338": "kVrqfYjkTdQ",  # Titanic
    "tt0048424": "e5_101m-4vI",  # La noche del cazador
    "tt0017136": "gdtZv3XROBY",  # Metrópolis
    "tt0095765": "C2-GX0Tltgw",  # Cinema Paradiso
    "tt0021749": "7vl7F8S4cpQ",  # Luces de la ciudad
    # Por título en minúsculas
    "toy story": "v-PJGYDrg70",
    "matrix": "vKQi3bBA1y8",
    "the matrix": "vKQi3bBA1y8",
    "titanic": "kVrqfYjkTdQ",
    "la noche del cazador": "e5_101m-4vI",
    "metrópolis": "gdtZv3XROBY",
    "cinema paradiso": "C2-GX0Tltgw",
    "luces de la ciudad": "7vl7F8S4cpQ",
}

def obtener_trailer_embed(pelicula):
    imdb_id = (pelicula.get("imdb_id") or "").strip()
    titulo = (pelicula.get("titulo") or "").strip().lower()
    video_id = TRAILERS_YOUTUBE.get(imdb_id) or TRAILERS_YOUTUBE.get(titulo)
    if video_id:
        return f"https://www.youtube.com/embed/{video_id}"
    return ""

# armo los 7 dias del calendario: el 0 es hoy, el 1 mañana y asi
def armar_dias(dia_elegido):
    dias = []

    for i in range(CANTIDAD_DIAS_CARTELERA):
        fecha = fechas.fecha_actual_argentina() + timedelta(days=i)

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
    return estreno is not None and estreno.date() > fechas.fecha_actual_argentina()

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

def texto_dia(dia):
    nombre = fechas.DIAS_DE_LA_SEMANA[dia.weekday()].capitalize()
    return f"{nombre} {dia.day} de {fechas.MESES[dia.month - 1]}"

# las funciones de la peli que todavia no pasaron y entran en el calendario, ordenadas
def armar_funciones_pelicula(funciones, pelicula_id):
    ahora = fechas.hora_actual_argentina()
    limite = fechas.fecha_actual_argentina() + timedelta(days=CANTIDAD_DIAS_CARTELERA)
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
            "lugar": f"{funcion.get('local_nombre', '')} · {funcion.get('sala_nombre', '')}",
            "idioma": funcion.get("idioma", ""),
            "precio": formatear_numero(a_numero(funcion.get("precio"))),
        })

    resultado.sort(key=lambda funcion: funcion["fecha_hora"])

    return resultado

def armar_horarios(funciones_pelicula, fecha):
    horarios = []
    for funcion in funciones_pelicula:
        if funcion["fecha_hora"].date() == fecha:
            horarios.append(funcion)

    return horarios

# para el popup agrupo las funciones por dia, ya vienen ordenadas
def armar_funciones_por_dia(funciones_pelicula):
    grupos = []

    for funcion in funciones_pelicula:
        dia = funcion["fecha_hora"].date()

        if not grupos or grupos[-1]["dia"] != dia:
            grupos.append({"dia": dia, "titulo": texto_dia(dia), "funciones": []})

        grupos[-1]["funciones"].append(funcion)

    return grupos

def armar_tarjeta(pelicula, funciones, fecha):
    clasificacion = pelicula.get("clasificacion") or ""
    funciones_pelicula = armar_funciones_pelicula(funciones, pelicula.get("id"))
    estreno_dt = fechas.leer_fecha(pelicula.get("fecha_estreno"))
    generos = nombres_generos(pelicula)

    return {
        "id": pelicula.get("id"),
        "titulo": pelicula.get("titulo"),
        "sinopsis": pelicula.get("sinopsis") or "",
        "poster_url": pelicula.get("poster_url"),
        "clasificacion": clasificacion,
        "es_atp": clasificacion.upper() == "ATP",
        "detalle": armar_detalle(pelicula),
        "generos": generos,
        "generos_texto": " · ".join(generos),
        "duracion": armar_duracion(pelicula),
        "anio": pelicula.get("anio") or (estreno_dt.year if estreno_dt else ""),
        "estreno": fechas.para_mostrar_fecha(pelicula.get("fecha_estreno")),
        "trailer_embed": obtener_trailer_embed(pelicula),
        "horarios": armar_horarios(funciones_pelicula, fecha),
        "funciones_por_dia": armar_funciones_por_dia(funciones_pelicula),
    }

# separo en cartel y proximos estrenos y filtro por genero si eligieron uno
def armar_cartelera(peliculas, funciones, fecha, genero):
    en_cartel = []
    proximas = []

    for pelicula in peliculas:
        # Si la pelicula fue dada de baja en el backoffice, no se mostrará
        if pelicula.get("activa") is False:
            continue
        
        if genero and genero not in nombres_generos(pelicula):
            continue

        tarjeta = armar_tarjeta(pelicula, funciones, fecha)

        if es_proxima(pelicula):
            proximas.append((fechas.leer_fecha(pelicula.get("fecha_estreno")), tarjeta))
        else:
            # Se mostrará la pelicula en la sección "En cartelera" si tiene al menos una función cargada
            if tarjeta["horarios"]:
                en_cartel.append(tarjeta)

    # los proximos los ordeno por fecha de estreno, el que sale antes primero
    proximas.sort(key=lambda par: par[0])
    proximas = [tarjeta for _, tarjeta in proximas]

    numerar(en_cartel)
    numerar(proximas)

    return en_cartel, proximas

# el numerito 01, 02 que va en cada tarjeta
def numerar(tarjetas):
    for i, tarjeta in enumerate(tarjetas, start=1):
        tarjeta["numero"] = f"{i:02d}"
