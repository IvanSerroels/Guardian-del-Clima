"""
config.py - Configuración central de GuardianClima ITBA.

Responsabilidades:
  * Cargar las API keys desde el archivo .env (patrón recomendado en el Anexo C).
    Las keys NUNCA se escriben en el código: se leen del entorno.
  * Definir las rutas de los archivos CSV y otras constantes compartidas.

Si la librería python-dotenv está instalada se usa; si no, se incluye un lector
mínimo de .env para que la app siga funcionando igual.
"""

import os

# ---------------------------------------------------------------------------
# Datos del grupo (aparecen en "Acerca de...")
# ---------------------------------------------------------------------------
NOMBRE_GRUPO = "Hemba"
DESARROLLADORES = [
    "Ivan Serroels",
    "Alfonso Laborde Postolov",
    "Santino Echaniz",
    "Malena Armagno",
    "Maria Josefina Carosella",
]

# ---------------------------------------------------------------------------
# Rutas de archivos (siempre relativas a la carpeta del proyecto, así la app
# funciona sin importar desde qué carpeta se ejecute)
# ---------------------------------------------------------------------------
CARPETA_BASE = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_USUARIOS = os.path.join(CARPETA_BASE, "usuarios_simulados.csv")
ARCHIVO_HISTORIAL = os.path.join(CARPETA_BASE, "historial_global.csv")
ARCHIVO_ENV = os.path.join(CARPETA_BASE, ".env")

# Encabezados de los CSV (el orden importa: es el orden de las columnas)
CAMPOS_USUARIOS = ["username", "password_simulada"]
CAMPOS_HISTORIAL = [
    "NombreDeUsuario",
    "Ciudad",
    "Fecha_Hora",
    "Temperatura_C",
    "Condicion_Clima",
    "Humedad_Porcentaje",
    "Viento_kmh",
]

# Formato de fecha/hora que se guarda en el historial (fácil de ordenar y de
# interpretar por Excel / Google Sheets)
FORMATO_FECHA_HORA = "%Y-%m-%d %H:%M:%S"


def _cargar_env_manual(ruta):
    """Lector mínimo de archivos .env (CLAVE=valor), usado si no está python-dotenv."""
    if not os.path.exists(ruta):
        return
    with open(ruta, encoding="utf-8-sig") as archivo:
        for linea in archivo:
            linea = linea.strip()
            if not linea or linea.startswith("#") or "=" not in linea:
                continue
            clave, valor = linea.split("=", 1)
            clave = clave.strip()
            valor = valor.strip().strip('"').strip("'")
            # No pisamos variables que ya existan en el entorno del sistema
            os.environ.setdefault(clave, valor)


def cargar_configuracion():
    """Carga el archivo .env en las variables de entorno."""
    try:
        from dotenv import load_dotenv  # python-dotenv

        load_dotenv(ARCHIVO_ENV)
    except ImportError:
        _cargar_env_manual(ARCHIVO_ENV)


def _leer_key(nombre):
    """Devuelve la key del entorno, o "" si falta o sigue con el valor de ejemplo."""
    valor = os.environ.get(nombre, "").strip()
    if not valor or valor.lower().startswith("tu_api_key") or valor.lower().startswith("tu_clave"):
        return ""
    return valor


def obtener_openweather_key():
    return _leer_key("OPENWEATHER_API_KEY")


def obtener_gemini_key():
    return _leer_key("GEMINI_API_KEY")


def obtener_modelo_gemini():
    """
    Modelo de Gemini a usar. Configurable en .env porque los nombres cambian seguido.
    Por defecto usamos el alias 'gemini-flash-latest', que Google apunta siempre al
    modelo Flash vigente (con capa gratuita), para no depender de un número de versión.
    """
    return os.environ.get("GEMINI_MODEL", "").strip() or "gemini-flash-latest"
