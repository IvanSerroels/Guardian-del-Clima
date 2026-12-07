"""
clima.py - Conexión con la API de OpenWeatherMap (Anexo A).

Flujo (Cloud Computing y Conectividad):
  nuestra app --(petición HTTP GET con requests)--> servidor de OpenWeatherMap
  nuestra app <--(respuesta JSON con los datos)---- servidor de OpenWeatherMap

Todas las fallas posibles (sin key, key inválida, ciudad inexistente, sin
internet, demora excesiva, respuesta inesperada) se capturan y se devuelven
como un mensaje claro: la app nunca se rompe por culpa de la API.
"""

from datetime import datetime

import requests

import config
import consola

URL_CLIMA_ACTUAL = "https://api.openweathermap.org/data/2.5/weather"


def obtener_clima_ciudad_owm(ciudad, api_key):
    """
    Consulta el clima actual de una ciudad.
    Devuelve (datos_json, None) si salió bien, o (None, mensaje_de_error).
    """
    if not api_key:
        return None, ("Falta la API key de OpenWeatherMap. Configurá OPENWEATHER_API_KEY "
                      "en el archivo .env (ver README).")

    parametros = {"q": ciudad, "appid": api_key, "units": "metric", "lang": "es"}
    try:
        respuesta = requests.get(URL_CLIMA_ACTUAL, params=parametros, timeout=10)
    except requests.exceptions.Timeout:
        return None, "El servicio de clima tardó demasiado en responder. Probá de nuevo en un rato."
    except requests.exceptions.ConnectionError:
        return None, "No hay conexión con el servicio de clima. Revisá tu conexión a internet."
    except requests.exceptions.RequestException as e:
        return None, f"Error de conexión/petición con OpenWeatherMap: {e}"

    codigo = respuesta.status_code
    if codigo == 200:
        try:
            return respuesta.json(), None
        except ValueError:
            return None, "OpenWeatherMap devolvió una respuesta que no se pudo interpretar."
    if codigo == 401:
        return None, ("API Key de OpenWeatherMap inválida o aún no activada "
                      "(una key nueva puede tardar hasta ~2 horas en activarse).")
    if codigo == 404:
        return None, f"Ciudad '{ciudad}' no encontrada. Revisá cómo está escrita (podés agregar el país: 'Rosario, AR')."
    if codigo == 429:
        return None, "Se superó el límite de consultas gratuitas de OpenWeatherMap. Esperá unos minutos."
    if codigo >= 500:
        return None, "El servicio de clima no está disponible en este momento (error del servidor)."
    return None, f"Error HTTP {codigo} al consultar OpenWeatherMap."


def extraer_datos_clima(datos):
    """
    Toma el JSON de la API y arma un diccionario simple con lo que usamos.
    El viento llega en m/s y lo pasamos a km/h (x 3.6).
    """
    try:
        principal = datos["main"]
        viento_ms = datos.get("wind", {}).get("speed", 0) or 0
        return {
            "ciudad": datos.get("name") or "Desconocida",
            "pais": datos.get("sys", {}).get("country", ""),
            "temperatura": round(float(principal["temp"]), 1),
            "sensacion": round(float(principal.get("feels_like", principal["temp"])), 1),
            "minima": round(float(principal.get("temp_min", principal["temp"])), 1),
            "maxima": round(float(principal.get("temp_max", principal["temp"])), 1),
            "humedad": int(principal.get("humidity", 0)),
            "presion": principal.get("pressure"),
            "descripcion": (datos.get("weather") or [{}])[0].get("description", "sin descripción").lower(),
            "viento_kmh": round(float(viento_ms) * 3.6, 1),
            "nubosidad": datos.get("clouds", {}).get("all"),
            "fecha_hora": datetime.now().strftime(config.FORMATO_FECHA_HORA),
        }
    except (KeyError, TypeError, ValueError, IndexError):
        return None


def icono_clima(descripcion):
    """Elige un ícono según la descripción del clima."""
    d = descripcion.lower()
    if "tormenta" in d:
        return "⛈️"
    if "nieve" in d:
        return "❄️"
    if "lluvia" in d or "llovizna" in d or "chubasco" in d:
        return "🌧️"
    if "niebla" in d or "neblina" in d or "bruma" in d or "calima" in d:
        return "🌫️"
    if "claro" in d or "despejado" in d:
        return "☀️"
    if "algo de nubes" in d or "dispersas" in d:
        return "⛅"
    if "nub" in d:
        return "☁️"
    return "🌡️"


def mostrar_clima(clima):
    """Muestra los datos del clima en una tarjeta (ver consola.mostrar_clima_tarjeta)."""
    consola.mostrar_clima_tarjeta(clima, icono_clima(clima["descripcion"]))


def consultar_clima(ciudad):
    """
    Consulta + extracción en un solo paso.
    Devuelve (clima_dict, None) o (None, mensaje_de_error).
    """
    datos, mensaje_error = obtener_clima_ciudad_owm(ciudad, config.obtener_openweather_key())
    if datos is None:
        return None, mensaje_error
    clima = extraer_datos_clima(datos)
    if clima is None:
        return None, "La respuesta del servicio de clima vino incompleta."
    return clima, None
