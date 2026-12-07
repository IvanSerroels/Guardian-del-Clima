"""
ia.py - Consejo de vestimenta con IA generativa (Google Gemini, capa gratuita).

Cómo nos conectamos:
  * Si está instalado el SDK oficial `google-genai`, se usa ese (Anexo B).
  * Si no, se llama a la misma API REST de Gemini con `requests`.
  Las dos vías hacen exactamente lo mismo; tener la segunda evita que la app
  dependa de un paquete extra.

REGLA DE ORO: si la IA falla (sin key, cuota agotada 429, modelo inexistente
404, sin conexión, etc.) se captura el error, se muestra
"No se pudo generar el consejo con IA en este momento" y la app sigue.
Como extra ofrecemos un consejo básico generado por reglas locales (sin IA).
"""

import requests

import config

MENSAJE_FALLA = "No se pudo generar el consejo con IA en este momento."
URL_GEMINI = "https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
TIEMPO_ESPERA = 20  # segundos por intento

# Modelos de respaldo (alias que Google mantiene apuntando a los modelos gratuitos vigentes).
# Se usan si el modelo configurado está saturado (503), no existe (404) o tarda demasiado.
MODELOS_RESPALDO = ["gemini-flash-latest", "gemini-flash-lite-latest"]


def construir_prompt(clima):
    """
    Diseño del prompt (ingeniería de prompts):
      - Rol claro (asesor de vestimenta).
      - Contexto con TODOS los datos climáticos relevantes.
      - Formato de salida acotado (breve, en viñetas) para que sea práctico
        y se lea bien en consola.
      - Restricciones (español rioplatense, sin inventar datos).
    """
    humedad = f"{clima['humedad']:.0f}%" if isinstance(clima.get("humedad"), (int, float)) else "sin dato"
    viento = f"{clima['viento_kmh']} km/h" if clima.get("viento_kmh") is not None else "sin dato"
    sensacion = f"{clima['sensacion']} °C" if clima.get("sensacion") is not None else "sin dato"
    return (
        "Sos un asesor de vestimenta práctico y amable. Con el siguiente clima, "
        "decime cómo vestirme hoy para salir a la calle.\n\n"
        f"Ciudad: {clima['ciudad']}\n"
        f"Temperatura: {clima['temperatura']} °C\n"
        f"Sensación térmica: {sensacion}\n"
        f"Condición: {clima['descripcion']}\n"
        f"Humedad: {humedad}\n"
        f"Viento: {viento}\n\n"
        "Respondé en español rioplatense, en máximo 5 viñetas cortas (una línea cada una): "
        "prenda superior, inferior, calzado, abrigo/accesorios (paraguas, gorra, protector solar, etc.) "
        "y un tip final. No uses markdown con asteriscos ni títulos. Basate solo en estos datos."
    )


def _texto_de_respuesta_rest(datos):
    """Extrae el texto de la respuesta JSON de la API REST de Gemini."""
    candidatos = datos.get("candidates") or []
    if not candidatos:
        motivo = (datos.get("promptFeedback") or {}).get("blockReason", "respuesta vacía")
        raise RuntimeError(f"La IA no devolvió texto ({motivo}).")
    partes = (candidatos[0].get("content") or {}).get("parts") or []
    texto = "".join(p.get("text", "") for p in partes).strip()
    if not texto:
        raise RuntimeError("La IA devolvió una respuesta vacía.")
    return texto


def _consultar_por_rest(api_key, modelo, prompt):
    """
    Llama a Gemini por HTTP con requests.
    Devuelve (texto, None, False) o (None, detalle, reintentable_con_otro_modelo).
    """
    try:
        respuesta = requests.post(
            URL_GEMINI.format(modelo=modelo),
            headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=TIEMPO_ESPERA,
        )
    except requests.exceptions.Timeout:
        return None, "la IA tardó demasiado en responder", True
    except requests.exceptions.ConnectionError:
        return None, "sin conexión con el servicio de IA", False
    except requests.exceptions.RequestException as e:
        return None, f"error de petición: {e}", False

    codigo = respuesta.status_code
    if codigo == 200:
        try:
            return _texto_de_respuesta_rest(respuesta.json()), None, False
        except (ValueError, RuntimeError) as e:
            return None, str(e), True
    return None, _explicar_codigo(codigo, modelo), _codigo_reintentable(codigo)


def _codigo_reintentable(codigo):
    """
    ¿Vale la pena probar con otro modelo? Sí si el modelo no existe (404) o el
    servicio está saturado (5xx). No si es la cuota (429) o la key (400/401/403),
    porque esos errores son de la cuenta y otro modelo fallaría igual.
    """
    return codigo == 404 or codigo >= 500


def _explicar_codigo(codigo, modelo):
    """Traduce los errores típicos del Anexo B a mensajes entendibles."""
    if codigo == 429:
        return ("cuota gratuita agotada (429 RESOURCE_EXHAUSTED). Esperá a que se renueve, "
                "o usá la cuenta de otro integrante. Generar otra key NO reinicia la cuota")
    if codigo == 404:
        return (f"el modelo '{modelo}' no existe o no está en la capa gratuita (404). "
                "Revisá GEMINI_MODEL en .env con la documentación oficial")
    if codigo in (400, 401, 403):
        return f"la API key de Gemini es inválida o no tiene permiso (HTTP {codigo})"
    if codigo >= 500:
        return f"el servicio de IA no está disponible (HTTP {codigo})"
    return f"error HTTP {codigo}"


def _consultar_por_sdk(genai, api_key, modelo, prompt):
    """Llama a Gemini con el SDK oficial google-genai (el del Anexo B)."""
    try:
        cliente = genai.Client(api_key=api_key)
        respuesta = cliente.models.generate_content(model=modelo, contents=prompt)
        texto = (respuesta.text or "").strip()
        if not texto:
            return None, "la IA devolvió una respuesta vacía", True
        return texto, None, False
    except Exception as e:  # el SDK puede lanzar muchos tipos de error: ninguno debe romper la app
        codigo = getattr(e, "code", None)
        if isinstance(codigo, int):
            return None, _explicar_codigo(codigo, modelo), _codigo_reintentable(codigo)
        return None, str(e), False


def obtener_consejo_ia(clima):
    """
    Pide el consejo a la IA. Devuelve (texto, None) si salió bien,
    o (None, detalle_del_error) si falló. Nunca lanza excepciones.

    Si el modelo elegido falla por un problema temporal (saturado, inexistente
    o muy lento), se prueba automáticamente con los modelos de respaldo.
    """
    try:
        api_key = config.obtener_gemini_key()
        if not api_key:
            return None, "falta GEMINI_API_KEY en el archivo .env (ver README)"
        prompt = construir_prompt(clima)
        try:
            from google import genai  # SDK oficial (opcional)
        except ImportError:
            genai = None
        usar_sdk = genai is not None and hasattr(genai, "Client")

        # Modelo configurado primero, después los de respaldo (sin repetir)
        modelos = []
        for modelo in [config.obtener_modelo_gemini()] + MODELOS_RESPALDO:
            if modelo not in modelos:
                modelos.append(modelo)

        detalle = "no se pudo consultar ningún modelo"
        for modelo in modelos:
            if usar_sdk:
                texto, detalle, reintentable = _consultar_por_sdk(genai, api_key, modelo, prompt)
            else:
                texto, detalle, reintentable = _consultar_por_rest(api_key, modelo, prompt)
            if texto:
                return texto, None
            if not reintentable:
                break
        return None, detalle
    except Exception as e:  # red de seguridad final
        return None, f"error inesperado: {e}"


def consejo_basico_local(clima):
    """
    (Extra) Consejo de respaldo por reglas simples, SIN IA, para cuando la API
    falla. Se muestra aclarando que no fue generado por inteligencia artificial.
    """
    temperatura = clima["temperatura"]
    descripcion = clima.get("descripcion", "").lower()
    viento = clima.get("viento_kmh") or 0
    consejos = []
    if temperatura < 5:
        consejos.append("Hace mucho frío: campera gruesa, bufanda, gorro y guantes.")
    elif temperatura < 12:
        consejos.append("Está frío: abrigo o campera, buzo y pantalón largo.")
    elif temperatura < 18:
        consejos.append("Está fresco: buzo liviano o campera de entretiempo.")
    elif temperatura < 25:
        consejos.append("Temperatura agradable: remera o camisa y algo liviano por si refresca.")
    else:
        consejos.append("Hace calor: ropa liviana y clara, gorra y protector solar.")
    if any(p in descripcion for p in ("lluvia", "llovizna", "tormenta", "chubasco")):
        consejos.append("Llevá paraguas o campera impermeable y calzado que no se moje.")
    if "nieve" in descripcion:
        consejos.append("Calzado con buen agarre e impermeable.")
    if viento >= 30:
        consejos.append("Hay bastante viento: preferí una campera rompevientos.")
    return consejos
