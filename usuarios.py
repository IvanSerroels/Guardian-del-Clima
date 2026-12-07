"""
usuarios.py - Gestión SIMULADA de usuarios y validación de contraseñas.

ADVERTENCIA (requisito del enunciado):
  Este módulo guarda las contraseñas en TEXTO PLANO en usuarios_simulados.csv.
  Es una SIMULACIÓN con fines educativos y NO es seguro. En un sistema real
  las contraseñas nunca se guardan: se guarda un HASH con sal (salt) generado
  por un algoritmo lento diseñado para contraseñas (bcrypt, scrypt, Argon2 o
  PBKDF2). Al iniciar sesión se vuelve a calcular el hash de lo que escribe el
  usuario y se compara con el guardado.

Criterios de seguridad de contraseña elegidos por el grupo (todos obligatorios):
  1. Longitud mínima de 8 caracteres.
  2. Al menos una letra MAYÚSCULA.
  3. Al menos una letra minúscula.
  4. Al menos un número.
  5. Al menos un carácter especial (!, @, #, $, %, ...).
  6. Sin espacios.
  7. No debe contener el nombre de usuario.
  8. No debe ser una contraseña común / filtrada (lista de ejemplo).
"""

import csv
import os
import re
import secrets
import string

import config
import consola

LONGITUD_MINIMA = 8
CARACTERES_ESPECIALES = "!@#$%^&*()-_=+[]{};:,.<>/?\\|~`'\""

# Pequeña lista de contraseñas muy usadas (en la vida real se consulta una
# base mucho más grande, como la de "Have I Been Pwned").
CONTRASENAS_COMUNES = {
    "123456", "12345678", "123456789", "1234567890", "password", "password1",
    "contraseña", "contrasena", "qwerty", "qwerty123", "abc123", "111111",
    "admin", "admin123", "iloveyou", "teamo", "bocajuniors", "riverplate",
    "argentina", "itba", "itba2024", "itba2025", "itba2026", "guardianclima",
    "password123", "passw0rd", "p@ssw0rd", "p@ssword1", "qwerty1!", "Password1!",
    "Nube#Tango47Faro",  # el ejemplo que muestra la propia app: no se puede usar tal cual
}


# ---------------------------------------------------------------------------
# Validación de contraseñas
# ---------------------------------------------------------------------------
def validar_contrasena(contrasena, username=""):
    """
    Valida una contraseña contra los criterios del grupo.

    Devuelve una tupla (es_valida, reglas_incumplidas, recomendaciones):
      * es_valida: True si cumple TODOS los criterios.
      * reglas_incumplidas: lista de textos con cada regla que falló.
      * recomendaciones: lista de sugerencias concretas para mejorarla.
    """
    fallas = []
    recomendaciones = []

    if len(contrasena) < LONGITUD_MINIMA:
        fallas.append(f"tener al menos {LONGITUD_MINIMA} caracteres (tiene {len(contrasena)})")
        recomendaciones.append("alargarla: una frase de varias palabras es fácil de recordar y difícil de adivinar")
    if not re.search(r"[A-ZÁÉÍÓÚÑ]", contrasena):
        fallas.append("incluir al menos una letra MAYÚSCULA")
        recomendaciones.append("poner alguna mayúscula en el medio, no solo al principio")
    if not re.search(r"[a-záéíóúñ]", contrasena):
        fallas.append("incluir al menos una letra minúscula")
        recomendaciones.append("combinar minúsculas con mayúsculas")
    if not re.search(r"\d", contrasena):
        fallas.append("incluir al menos un número")
        recomendaciones.append("agregar números que no sean tu fecha de nacimiento ni '123'")
    if not any(c in CARACTERES_ESPECIALES for c in contrasena):
        fallas.append("incluir al menos un carácter especial (ej. ! @ # $ % & *)")
        recomendaciones.append("sumar símbolos como ! # % & ? entre las palabras")
    if " " in contrasena:
        fallas.append("no contener espacios")
        recomendaciones.append("reemplazar los espacios por guiones o símbolos")
    if username and len(username) >= 3 and username.lower() in contrasena.lower():
        fallas.append("no contener tu nombre de usuario")
        recomendaciones.append("evitar datos personales (usuario, nombre, fechas)")
    if contrasena.lower() in {c.lower() for c in CONTRASENAS_COMUNES}:
        fallas.append("no ser una contraseña común o conocida")
        recomendaciones.append("no usar contraseñas populares: son lo primero que prueba un atacante")

    return (len(fallas) == 0, fallas, recomendaciones)


def calcular_fortaleza(contrasena):
    """
    (Función extra) Devuelve un puntaje 0-5 y una etiqueta de fortaleza.
    Sirve para mostrarle al usuario que siempre se puede ir un paso más allá.
    """
    puntos = 0
    if len(contrasena) >= LONGITUD_MINIMA:
        puntos += 1
    if len(contrasena) >= 12:
        puntos += 1
    if re.search(r"[A-ZÁÉÍÓÚÑ]", contrasena) and re.search(r"[a-záéíóúñ]", contrasena):
        puntos += 1
    if re.search(r"\d", contrasena):
        puntos += 1
    if any(c in CARACTERES_ESPECIALES for c in contrasena):
        puntos += 1
    etiquetas = ["Muy débil", "Débil", "Débil", "Regular", "Fuerte", "Muy fuerte"]
    return puntos, etiquetas[puntos]


def generar_contrasena_sugerida(longitud=14):
    """
    (Función extra) Genera una contraseña aleatoria fuerte con el módulo
    `secrets` (criptográficamente seguro, a diferencia de `random`).
    Garantiza al menos un carácter de cada tipo.
    """
    simbolos = "!@#$%&*?-_+="
    alfabeto = string.ascii_letters + string.digits + simbolos
    while True:
        candidata = "".join(secrets.choice(alfabeto) for _ in range(longitud))
        es_valida, _, _ = validar_contrasena(candidata)
        if es_valida:
            return candidata


# ---------------------------------------------------------------------------
# Persistencia en usuarios_simulados.csv
# ---------------------------------------------------------------------------
def asegurar_archivo_usuarios():
    """Crea usuarios_simulados.csv con su encabezado si no existe o está vacío."""
    if not os.path.exists(config.ARCHIVO_USUARIOS) or os.path.getsize(config.ARCHIVO_USUARIOS) == 0:
        with open(config.ARCHIVO_USUARIOS, "w", newline="", encoding="utf-8") as archivo:
            csv.writer(archivo).writerow(config.CAMPOS_USUARIOS)


def leer_usuarios():
    """
    Lee usuarios_simulados.csv y devuelve un diccionario {username: password}.
    Si el archivo no existe lo crea vacío; si está dañado informa y devuelve {}.
    """
    try:
        asegurar_archivo_usuarios()
        usuarios = {}
        with open(config.ARCHIVO_USUARIOS, newline="", encoding="utf-8-sig") as archivo:
            for fila in csv.DictReader(archivo):
                nombre = (fila.get("username") or "").strip()
                if nombre:
                    usuarios[nombre] = fila.get("password_simulada") or ""
        return usuarios
    except (OSError, csv.Error) as e:
        consola.error(f"No se pudo leer el archivo de usuarios: {e}")
        return {}


def existe_usuario(username):
    """True si el usuario ya está registrado (sin distinguir mayúsculas)."""
    return username.lower() in (u.lower() for u in leer_usuarios())


def guardar_usuario(username, contrasena):
    """Agrega una fila nueva a usuarios_simulados.csv. Devuelve True si pudo."""
    try:
        asegurar_archivo_usuarios()
        with open(config.ARCHIVO_USUARIOS, "a", newline="", encoding="utf-8") as archivo:
            csv.writer(archivo).writerow([username, contrasena])
        return True
    except OSError as e:
        consola.error(f"No se pudo guardar el usuario: {e}")
        return False


def verificar_credenciales(username, contrasena):
    """
    Compara las credenciales con las del CSV.
    Devuelve el nombre de usuario tal como está registrado, o None si fallan.
    """
    for nombre, clave in leer_usuarios().items():
        if nombre.lower() == username.lower() and clave == contrasena:
            return nombre
    return None


def validar_nombre_usuario(username):
    """Reglas para el nombre de usuario. Devuelve un mensaje de error o None si es válido."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,20}", username):
        return ("El usuario debe tener entre 3 y 20 caracteres y usar solo letras, "
                "números, punto, guion o guion bajo (sin espacios ni tildes).")
    return None


# ---------------------------------------------------------------------------
# Flujos interactivos (Menú de Acceso)
# ---------------------------------------------------------------------------
MAX_INTENTOS_LOGIN = 3


def flujo_iniciar_sesion():
    """
    Opción 1 del Menú de Acceso. Pide usuario y contraseña y los verifica.
    Permite reintentar o volver al menú. Devuelve el usuario logueado o None.
    """
    consola.titulo("INICIAR SESIÓN")
    intentos = 0
    while True:
        username = consola.pedir_texto("Usuario: ")
        contrasena = consola.pedir_contrasena("Contraseña: ")
        usuario = verificar_credenciales(username, contrasena)
        if usuario:
            consola.exito(f"¡Bienvenido/a, {usuario}!")
            return usuario

        intentos += 1
        consola.error("Usuario o contraseña incorrectos.")
        # Por seguridad no decimos cuál de los dos falló (evita enumerar usuarios).
        if intentos >= MAX_INTENTOS_LOGIN:
            consola.aviso(f"Alcanzaste {MAX_INTENTOS_LOGIN} intentos fallidos. Volvés al Menú de Acceso.")
            return None
        if not consola.confirmar("¿Querés reintentar?"):
            return None


def flujo_registrar_usuario():
    """
    Opción 2 del Menú de Acceso. Registra un usuario nuevo validando la
    contraseña. Devuelve el username (para el auto-login) o None si se cancela.
    """
    consola.titulo("REGISTRAR NUEVO USUARIO")
    consola.info("(Escribí 'cancelar' en cualquier momento para volver al menú)")

    # 1) Nombre de usuario único y válido
    while True:
        username = consola.pedir_texto("Nuevo nombre de usuario: ")
        if username.lower() == "cancelar":
            return None
        problema = validar_nombre_usuario(username)
        if problema:
            consola.aviso(problema)
            continue
        if existe_usuario(username):
            consola.aviso(f"El usuario '{username}' ya existe. Elegí otro nombre.")
            continue
        break

    # 2) Contraseña que cumpla los criterios de seguridad
    consola.tarjeta("🔒 Requisitos de la contraseña", [
        f"• Mínimo {LONGITUD_MINIMA} caracteres, sin espacios",
        "• Al menos una mayúscula, una minúscula, un número y un símbolo",
        "• No puede contener tu usuario ni ser una contraseña común",
        "",
        "Escribí 'sugerir' para que la app te genere una contraseña segura.",
    ])

    while True:
        contrasena = consola.pedir_contrasena("Contraseña: ")
        if contrasena.strip().lower() == "cancelar":
            return None
        if contrasena.strip().lower() == "sugerir":
            sugerida = generar_contrasena_sugerida()
            consola.info(f"Contraseña sugerida: {sugerida}")
            consola.info("Si te gusta, anotala en un lugar seguro (idealmente un gestor de contraseñas)")
            consola.info("y escribila a continuación. Si no, escribí la tuya.")
            continue

        es_valida, fallas, recomendaciones = validar_contrasena(contrasena, username)
        if not es_valida:
            consola.error("Tu contraseña no cumple con:")
            consola.lista(fallas, simbolo="✖", color=consola.ROJO)
            consola.info("Para una más segura, considerá:")
            consola.lista(recomendaciones, simbolo="➜", color=consola.VERDE)
            consola.info("Ejemplo de estructura robusta: Palabra + Símbolo + Palabra + Número,")
            consola.info("como 'Nube#Tango47Faro' (¡no uses este ejemplo literal!).")
            continue

        confirmacion = consola.pedir_contrasena("Repetí la contraseña: ")
        if confirmacion != contrasena:
            consola.aviso("Las contraseñas no coinciden. Volvé a intentarlo.")
            continue

        puntos, etiqueta = calcular_fortaleza(contrasena)
        consola.exito(f"Contraseña aceptada. Fortaleza: {etiqueta} ({puntos}/5)")
        if puntos < 5:
            consola.info("Tip: con 12 o más caracteres sería todavía más difícil de romper.")
        break

    # 3) Guardar y auto-login
    if guardar_usuario(username, contrasena):
        consola.exito(f"Usuario '{username}' registrado correctamente. Ingresando...")
        return username
    return None
