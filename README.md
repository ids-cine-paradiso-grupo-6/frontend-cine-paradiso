# 🎬 Cine Paradiso - Frontend Web (Flask + Jinja2)

Esta es la aplicación web cliente y panel de administración (Backoffice) para el proyecto **Cine Paradiso**. Está desarrollada en Python con Flask utilizando renderizado del lado del servidor (SSR) mediante plantillas Jinja2 y una arquitectura limpia en 3 capas.

La comunicación con el backend API se realiza exclusivamente del lado del servidor utilizando la librería `requests` (a través de un cliente centralizado en `api_client.py`), cumpliendo con la restricción estricta de "no fetch/axios cliente".

## 🚀 Tecnologías Utilizadas

* **Python 3.x**
* **Flask** (Framework web SSR)
* **Jinja2** (Motor de plantillas HTML)
* **Requests** (Cliente HTTP interno para consumir la API Backend)
* **python-dotenv** (Gestión de variables de entorno)

## 🏗️ Arquitectura y Organización del Código

El proyecto sigue una estructura modular donde la lógica de la interfaz se desacopla en **vistas públicas/cliente** y **módulos administrativos (Backoffice)** utilizando sufijos explícitos (`_cliente` y `_admin`):

* `/src/routes`: Blueprints de Flask que manejan las rutas web, llamadas a validadores y renderizado de plantillas.
* `/src/services`: Módulos que consumen la API REST del backend usando `api_client.py`.
* `/src/validators`: Funciones que sanitizan y comprueban los datos de los formularios (`request.form`) utilizando utilidades centralizadas (`common.py`).
* `/src/abm.py`: Motor genérico para renderizar dinámicamente tablas de listado, búsquedas y formularios de edición para el Backoffice.
* `/templates`: Contiene la maquetación Jinja2 dividida entre `admin/` e interfaces de clientes.
* `app.py`: Punto de entrada principal donde se registran todos los Blueprints.

## ⚙️ Instalación y Configuración Local

### 1. Clonar el repositorio
```bash
git clone <url-del-repositorio-frontend>
cd frontend
```

### 2. Crear y activar el entorno virtual
```bash
# En Windows
python -m venv venv
venv\Scripts\activate

# En macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
Copiá el archivo `.env.example` a `.env` y asegurate de configurar la URL del backend:
```env
SECRET_KEY=clave_secreta_desarrollo
API_URL=http://127.0.0.1:5000
API_TIMEOUT=10
```

### 5. Ejecutar la aplicación
```bash
python app.py
```
La aplicación web se levantará por defecto en `http://127.0.0.1:8080`.

## 📌 Convención de Nomenclatura de Archivos

Para evitar acoplamientos y colisiones entre la app pública y el Backoffice, se estableció la siguiente estructura de nombres dentro de `/src`:

| Dominio | Módulo | Routes | Service | Validator |
|---|---|---|---|---|
| **Auth Cliente** | Público | `auth_cliente_routes.py` | `auth_cliente_service.py` | `auth_cliente_validator.py` |
| **Auth Admin** | Backoffice | `auth_admin_routes.py` | `auth_admin_service.py` | — |
| **Usuarios Cliente** | Público | `usuarios_cliente_routes.py` | `usuarios_cliente_service.py` | `usuarios_cliente_validator.py` |
| **Usuarios Admin** | Backoffice | `usuarios_admin_routes.py` | `usuarios_admin_service.py` | `usuarios_admin_validator.py` |
| **Servicios Cliente** | Público | `servicios_cliente_routes.py` | `servicios_cliente_service.py` | `servicios_cliente_validator.py` |
| **Servicios Admin** | Backoffice | `servicios_admin_routes.py` | `servicios_admin_service.py` | `servicios_admin_validator.py` |
| **Peliculas Cliente** | Público | `peliculas_cliente_routes.py` | `peliculas_cliente_service.py` | `peliculas_cliente_validator.py` |
| **Peliculas Admin** | Backoffice | `peliculas_admin_routes.py` | `peliculas_admin_service.py` | `peliculas_admin_validator.py` |
| **Funciones Cliente** | Público | `funciones_cliente_routes.py` | `funciones_cliente_service.py` | `funciones_cliente_validator.py` |
| **Funciones Admin** | Backoffice | `funciones_admin_routes.py` | `funciones_admin_service.py` | `funciones_admin_validator.py` |

---

## 🛠️ Desarrollo e Integración

Cualquier nuevo módulo debe implementar sus funciones de lectura/escritura en la capa `services/` a través de `api_client.py` y registrar su respectivo `Blueprint` en `app.py`.
