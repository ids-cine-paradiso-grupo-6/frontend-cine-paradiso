#!/bin/bash
set -e

echo "=== Configuración del entorno ==="

#1 Dependencias del sistema:
echo "Instalando dependencias del sistema (curl, pip, venv)..."
sudo apt update && sudo apt install -y curl python3-pip python3-venv

#2 Entorno virtual de Python:
echo "Creando entorno virtual..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Entorno virtual creado"
else
    echo "El entorno virtual ya existe"
fi

#3 Dependencias de Python:
venv/bin/pip install --upgrade pip
venv/bin/pip install -r requirements.txt

#4 Variables de entorno:
if [ ! -f ".env" ]; then
    cp .env.example .env
    CLAVE=$(venv/bin/python -c "import secrets; print(secrets.token_hex(32))")
    sed -i "s/^SECRET_KEY=.*/SECRET_KEY=${CLAVE}/" .env
fi

echo "Listo. Para ejecutar: source venv/bin/activate && python3 app.py"