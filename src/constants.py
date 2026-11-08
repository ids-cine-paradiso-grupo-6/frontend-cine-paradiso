import os

from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
API_URL = os.getenv("API_URL", "http://127.0.0.1:5000").rstrip("/")
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "10"))

ROL_ADMIN = "admin"

PESTANAS_FUNCIONES_Y_SALAS = [
    {"titulo": "Funciones", "ruta": "/admin/funciones"},
    {"titulo": "Salas", "ruta": "/admin/salas"},
]