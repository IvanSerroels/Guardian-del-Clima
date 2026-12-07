"""
main.py - Punto de entrada de GuardianClima ITBA.

Ejecutar con:   python main.py

Estructura de la app (módulos):
  main.py      -> menús y flujo general (este archivo)
  config.py    -> carga de .env, rutas y constantes
  consola.py   -> entrada/salida por consola con validación
  usuarios.py  -> registro, login y validación de contraseñas (simulado)
  clima.py     -> conexión con OpenWeatherMap
  historial.py -> historial_global.csv, historial personal y estadísticas
  ia.py        -> consejo de vestimenta con IA generativa (Gemini)
  acerca.py    -> texto de "Acerca de..."
"""

import sys

import acerca
import clima
import config
import consola
import historial
import ia
import usuarios


# ---------------------------------------------------------------------------
# Opciones del Menú Principal
# ---------------------------------------------------------------------------
def opcion_consultar_clima(sesion):
    """Opción 1: consultar clima actual y guardarlo en el historial global."""
    consola.titulo("CONSULTAR CLIMA ACTUAL")
    ciudad = consola.pedir_texto("Ciudad (ej. Buenos Aires o 'Rosario, AR'): ")
    consola.info("Consultando OpenWeatherMap...")
    datos_clima, mensaje_error = clima.consultar_clima(ciudad)
    if datos_clima is None:
        consola.error(mensaje_error)
        return
    clima.mostrar_clima(datos_clima)
    sesion["ultimo_clima"] = datos_clima  # para la opción 4
    if historial.guardar_consulta(sesion["usuario"], datos_clima):
        consola.exito("Consulta guardada en historial_global.csv")


def elegir_clima_para_consejo(sesion):
    """Opción 4, paso 1: decidir qué datos de clima usar. Devuelve un dict o None."""
    ultimo = sesion.get("ultimo_clima")
    propias = historial.consultas_de_usuario(sesion["usuario"])
    if ultimo is None and propias:
        ultimo = historial.registro_a_clima(propias[-1])

    items = []
    if ultimo:
        items.append(("1", f"Última: {ultimo['ciudad']}",
                      f"{ultimo['temperatura']} °C, {ultimo['descripcion']} ({ultimo['fecha_hora']})"))
    items += [("2", "De mi historial", "Elegir una de mis consultas guardadas"),
              ("3", "Consulta nueva", "Buscar el clima de otra ciudad"),
              ("0", "Volver", "Regresar al menú principal")]
    consola.menu("¿Con qué datos de clima querés el consejo?", items)
    eleccion = consola.pedir_opcion("Opción: ", [o[0] for o in items])

    if eleccion == "1":
        return ultimo
    if eleccion == "2":
        if not propias:
            consola.aviso("Todavía no tenés consultas en el historial.")
            return None
        recientes = propias[-10:]  # las 10 más recientes
        consola.imprimir_tabla(
            ["#", "Fecha y hora", "Ciudad", "Temp.", "Condición"],
            [[i, r["Fecha_Hora"], r["Ciudad"], f"{r['Temperatura_C']:.1f} °C", r["Condicion_Clima"]]
             for i, r in enumerate(recientes, start=1)],
        )
        numero = consola.pedir_opcion("Número de consulta: ", [str(i) for i in range(1, len(recientes) + 1)])
        return historial.registro_a_clima(recientes[int(numero) - 1])
    if eleccion == "3":
        opcion_consultar_clima(sesion)
        return sesion.get("ultimo_clima") if sesion.get("ultimo_clima") is not ultimo else None
    return None


def opcion_consejo_ia(sesion):
    """Opción 4: consejo de vestimenta con IA."""
    consola.titulo("CONSEJO IA: ¿CÓMO ME VISTO HOY?")
    datos_clima = elegir_clima_para_consejo(sesion)
    if datos_clima is None:
        return

    consola.info(f"Pidiendo consejo a la IA para {datos_clima['ciudad']} "
                 f"({datos_clima['temperatura']} °C, {datos_clima['descripcion']})...")
    consejo, detalle_error = ia.obtener_consejo_ia(datos_clima)

    if consejo:
        lineas = [linea.strip() for linea in consejo.splitlines() if linea.strip()]
        consola.tarjeta(f"✨ Consejo de la IA para {datos_clima['ciudad']}", lineas)
        return

    # La IA falló: lo informamos claramente y la app sigue funcionando.
    consola.error(ia.MENSAJE_FALLA)
    consola.info(f"Detalle: {detalle_error}.")
    consola.tarjeta("Consejo básico (generado por reglas locales, SIN IA)",
                    [f"• {c}" for c in ia.consejo_basico_local(datos_clima)], color=consola.GRIS)


# ---------------------------------------------------------------------------
# Menús
# ---------------------------------------------------------------------------
def menu_principal(usuario):
    """Menú Principal (post-login). Vuelve cuando el usuario cierra sesión."""
    sesion = {"usuario": usuario, "ultimo_clima": None}
    acciones = {
        "1": lambda: opcion_consultar_clima(sesion),
        "2": lambda: historial.mostrar_historial_personal(usuario),
        "3": historial.mostrar_estadisticas,
        "4": lambda: opcion_consejo_ia(sesion),
        "5": acerca.mostrar_acerca_de,
    }
    opciones = [
        ("1", "Clima ahora", "Consultá una ciudad; queda en el historial"),
        ("2", "Mi historial", "Tus consultas anteriores, filtradas por ciudad"),
        ("3", "Estadísticas", "Ranking, promedios y Excel con 3 gráficos"),
        ("4", "¿Cómo me visto?", "Consejo de ropa generado con IA (Gemini)"),
        ("5", "Acerca de", "Cómo funciona la app y quiénes la hicimos"),
        ("6", "Cerrar sesión", "Volver al menú de acceso"),
    ]
    while True:
        consola.limpiar()
        consola.banner()
        consola.menu("Menú principal", opciones, encabezado=f"👤 Usuario activo: {usuario}")
        opcion = consola.pedir_opcion("Elegí una opción (1-6): ", [o[0] for o in opciones])
        if opcion == "6":
            consola.exito(f"Sesión de {usuario} cerrada. ¡Hasta luego!")
            return
        ejecutar_seguro(acciones[opcion])
        consola.pausa()


def menu_acceso():
    """Menú de Acceso (pre-login). Es el primer menú que ve el usuario."""
    opciones = [
        ("1", "Iniciar sesión", "Entrá con tu usuario y contraseña"),
        ("2", "Crear cuenta", "Registrate con una contraseña segura"),
        ("3", "Salir", "Cerrar GuardianClima"),
    ]
    limpiar_pantalla = True
    while True:
        if limpiar_pantalla:
            consola.limpiar()
            consola.banner()
            verificar_configuracion()
        consola.menu("Menú de acceso", opciones)
        opcion = consola.pedir_opcion("Elegí una opción (1-3): ", [o[0] for o in opciones])
        if opcion == "3":
            consola.exito("¡Gracias por usar GuardianClima ITBA!")
            return

        usuario = ejecutar_seguro(
            usuarios.flujo_iniciar_sesion if opcion == "1" else usuarios.flujo_registrar_usuario
        )
        if usuario:
            # Pausa para que se lea el mensaje de bienvenida / "Contraseña aceptada"
            consola.pausa("Enter para ingresar al menú principal")
            menu_principal(usuario)  # login exitoso o auto-login tras el registro
        # Si el login/registro falló, no limpiamos para que se lea el mensaje
        limpiar_pantalla = bool(usuario)


def ejecutar_seguro(funcion):
    """
    Ejecuta una opción atrapando cualquier error inesperado, para que la app
    NUNCA se cierre de golpe: se informa y se vuelve al menú.
    """
    try:
        return funcion()
    except KeyboardInterrupt:
        print()
        consola.aviso("Operación cancelada. Volviendo al menú.")
    except Exception as e:  # red de seguridad general
        consola.error(f"Ocurrió un error inesperado: {e}. La aplicación sigue funcionando.")
    return None


def verificar_configuracion():
    """Avisa al inicio si faltan las API keys (la app igual arranca)."""
    if not config.obtener_openweather_key():
        consola.aviso("No se encontró OPENWEATHER_API_KEY en .env: la consulta de clima no va a funcionar.")
    if not config.obtener_gemini_key():
        consola.aviso("No se encontró GEMINI_API_KEY en .env: el consejo IA usará el modo básico.")


def main():
    # En Windows, forzamos UTF-8 para que tildes y símbolos (°) se vean bien
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass

    config.cargar_configuracion()
    usuarios.asegurar_archivo_usuarios()
    historial.asegurar_archivo_historial()
    try:
        menu_acceso()
    except (KeyboardInterrupt, EOFError):
        print()
        consola.info("Aplicación cerrada por el usuario. ¡Hasta luego!")


if __name__ == "__main__":
    main()
