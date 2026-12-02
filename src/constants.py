import os

from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
API_URL = os.getenv("API_URL", "http://127.0.0.1:5000").rstrip("/")
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "10"))

ROL_ADMIN = "admin"

# cuantos dias muestro en el calendario de la cartelera
CANTIDAD_DIAS_CARTELERA = 7

# nombres cortos para el calendario, el weekday() de python da 0 para el lunes
DIAS_CORTOS = ["LUN", "MAR", "MIÉ", "JUE", "VIE", "SÁB", "DOM"]
MESES_CORTOS = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]

# argentina esta en UTC-3 todo el año y el servidor de vercel trabaja en UTC
HORAS_ARGENTINA_RESPECTO_UTC = -3
