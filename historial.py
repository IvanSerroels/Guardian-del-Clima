"""
historial.py - Historial global de consultas y estadísticas (Análisis de Datos).

historial_global.csv es la fuente de datos de toda la app y de los gráficos
de Excel. La app lo crea y lo actualiza por código (nunca a mano).

Columnas: NombreDeUsuario, Ciudad, Fecha_Hora, Temperatura_C,
          Condicion_Clima, Humedad_Porcentaje, Viento_kmh
"""

import csv
import os
from collections import Counter
from datetime import datetime

import config
import consola


# ---------------------------------------------------------------------------
# Lectura / escritura del CSV
# ---------------------------------------------------------------------------
def asegurar_archivo_historial():
    """Crea historial_global.csv con su encabezado si no existe o está vacío."""
    if not os.path.exists(config.ARCHIVO_HISTORIAL) or os.path.getsize(config.ARCHIVO_HISTORIAL) == 0:
        # utf-8-sig agrega una marca (BOM) que ayuda a Excel a mostrar bien las tildes
        with open(config.ARCHIVO_HISTORIAL, "w", newline="", encoding="utf-8-sig") as archivo:
            csv.writer(archivo).writerow(config.CAMPOS_HISTORIAL)


def guardar_consulta(username, clima):
    """Agrega una consulta como nueva fila en historial_global.csv. Devuelve True si pudo."""
    try:
        asegurar_archivo_historial()
        fila = {
            "NombreDeUsuario": username,
            "Ciudad": clima["ciudad"],
            "Fecha_Hora": clima["fecha_hora"],
            "Temperatura_C": clima["temperatura"],
            "Condicion_Clima": clima["descripcion"],
            "Humedad_Porcentaje": clima["humedad"],
            "Viento_kmh": clima["viento_kmh"],
        }
        with open(config.ARCHIVO_HISTORIAL, "a", newline="", encoding="utf-8") as archivo:
            csv.DictWriter(archivo, fieldnames=config.CAMPOS_HISTORIAL).writerow(fila)
        return True
    except OSError as e:
        consola.error(f"No se pudo guardar la consulta en el historial: {e}")
        return False


def _a_float(valor):
    """Convierte a float tolerando coma decimal o celdas vacías. Devuelve None si no se puede."""
    try:
        return float(str(valor).replace(",", "."))
    except (TypeError, ValueError):
        return None


def leer_historial():
    """
    Lee todo historial_global.csv y devuelve una lista de diccionarios.
    Las filas dañadas (ej. temperatura no numérica) se descartan sin romper la app.
    """
    try:
        asegurar_archivo_historial()
        registros = []
        with open(config.ARCHIVO_HISTORIAL, newline="", encoding="utf-8-sig") as archivo:
            for fila in csv.DictReader(archivo):
                temperatura = _a_float(fila.get("Temperatura_C"))
                if not fila.get("Ciudad") or temperatura is None:
                    continue
                fila["Temperatura_C"] = temperatura
                fila["Humedad_Porcentaje"] = _a_float(fila.get("Humedad_Porcentaje"))
                fila["Viento_kmh"] = _a_float(fila.get("Viento_kmh"))
                registros.append(fila)
        return registros
    except (OSError, csv.Error) as e:
        consola.error(f"No se pudo leer el historial: {e}")
        return []


def consultas_de_usuario(username):
    """Todas las consultas de un usuario, de la más vieja a la más nueva."""
    propias = [r for r in leer_historial() if r.get("NombreDeUsuario", "").lower() == username.lower()]
    return sorted(propias, key=lambda r: r.get("Fecha_Hora", ""))


def registro_a_clima(registro):
    """Convierte una fila del historial al formato de diccionario de clima.py."""
    return {
        "ciudad": registro["Ciudad"],
        "temperatura": registro["Temperatura_C"],
        "descripcion": registro.get("Condicion_Clima", ""),
        "humedad": registro.get("Humedad_Porcentaje"),
        "viento_kmh": registro.get("Viento_kmh"),
        "fecha_hora": registro.get("Fecha_Hora", ""),
    }


# ---------------------------------------------------------------------------
# Opción 2: historial personal por ciudad
# ---------------------------------------------------------------------------
def mostrar_historial_personal(username):
    consola.titulo("MI HISTORIAL POR CIUDAD")
    propias = consultas_de_usuario(username)
    if not propias:
        consola.aviso("Todavía no hiciste consultas. Usá la opción 1 para consultar el clima.")
        return

    ciudades = sorted({r["Ciudad"] for r in propias})
    consola.info(f"Ciudades que consultaste: {', '.join(ciudades)}")
    ciudad = consola.pedir_texto("Ciudad a ver: ")

    buscada = consola.normalizar(ciudad)
    filtradas = [r for r in propias if consola.normalizar(r["Ciudad"]) == buscada]
    if not filtradas:
        consola.aviso(f"No tenés consultas registradas para '{ciudad}'.")
        return

    filas = []
    for r in filtradas:  # ya vienen ordenadas por fecha/hora
        fecha, _, hora = r.get("Fecha_Hora", "").partition(" ")
        filas.append([
            fecha, hora,
            f"{r['Temperatura_C']:.1f} °C",
            r.get("Condicion_Clima", ""),
            f"{r['Humedad_Porcentaje']:.0f} %" if r.get("Humedad_Porcentaje") is not None else "-",
            f"{r['Viento_kmh']:.1f} km/h" if r.get("Viento_kmh") is not None else "-",
        ])
    consola.subtitulo(f"{len(filtradas)} consulta(s) de {username} en {filtradas[0]['Ciudad']}")
    consola.imprimir_tabla(["Fecha", "Hora", "Temp.", "Condición", "Humedad", "Viento"], filas)

    temperaturas = [r["Temperatura_C"] for r in filtradas]
    consola.subtitulo("Resumen")
    consola.indicadores([
        ("Promedio", f"{sum(temperaturas) / len(temperaturas):.1f} °C"),
        ("Mínima", f"{min(temperaturas):.1f} °C"),
        ("Máxima", f"{max(temperaturas):.1f} °C"),
    ])


# ---------------------------------------------------------------------------
# Opción 3: estadísticas globales y exportación
# ---------------------------------------------------------------------------
def calcular_estadisticas(registros):
    """Calcula las estadísticas globales. Devuelve un diccionario (o None si no hay datos)."""
    if not registros:
        return None
    conteo_ciudades = Counter(r["Ciudad"] for r in registros)
    maximo = max(conteo_ciudades.values())
    temperaturas = [r["Temperatura_C"] for r in registros]
    return {
        "total": len(registros),
        "ciudades_top": sorted(c for c, n in conteo_ciudades.items() if n == maximo),  # contempla empates
        "consultas_top": maximo,
        "temperatura_promedio": sum(temperaturas) / len(temperaturas),
        "registro_max": max(registros, key=lambda r: r["Temperatura_C"]),
        "registro_min": min(registros, key=lambda r: r["Temperatura_C"]),
        "conteo_ciudades": conteo_ciudades,
        "conteo_condiciones": Counter(r.get("Condicion_Clima", "") for r in registros),
        "conteo_usuarios": Counter(r.get("NombreDeUsuario", "") for r in registros),
    }


def exportar_para_excel(registros):
    """
    (Extra) Exporta una copia del historial pensada para Excel en español:
    separador ';' y coma decimal, así los números no se importan como texto.
    """
    nombre = f"historial_para_excel_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    ruta = os.path.join(config.CARPETA_BASE, nombre)
    with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo, delimiter=";")
        escritor.writerow(config.CAMPOS_HISTORIAL)
        for r in sorted(registros, key=lambda r: r.get("Fecha_Hora", "")):
            escritor.writerow([
                r["NombreDeUsuario"], r["Ciudad"], r["Fecha_Hora"],
                str(r["Temperatura_C"]).replace(".", ","),
                r["Condicion_Clima"],
                "" if r["Humedad_Porcentaje"] is None else str(r["Humedad_Porcentaje"]).replace(".", ","),
                "" if r["Viento_kmh"] is None else str(r["Viento_kmh"]).replace(".", ","),
            ])
    return ruta


def mostrar_estadisticas():
    consola.titulo("ESTADÍSTICAS GLOBALES DE USO")
    registros = leer_historial()
    estadisticas = calcular_estadisticas(registros)
    if estadisticas is None:
        consola.aviso("El historial global está vacío: todavía no hay consultas para analizar.")
        return

    ciudades_top = ", ".join(estadisticas["ciudades_top"])
    r_max, r_min = estadisticas["registro_max"], estadisticas["registro_min"]
    consola.indicadores([
        ("Total de consultas", estadisticas["total"], "en el historial global"),
        ("Ciudad más consultada", ciudades_top, f"{estadisticas['consultas_top']} consultas"),
        ("Temperatura promedio", f"{estadisticas['temperatura_promedio']:.1f} °C", "de todas las consultas"),
        ("Más alta", f"{r_max['Temperatura_C']:.1f} °C", f"{r_max['Ciudad']} · {r_max['Fecha_Hora'][:10]}"),
        ("Más baja", f"{r_min['Temperatura_C']:.1f} °C", f"{r_min['Ciudad']} · {r_min['Fecha_Hora'][:10]}"),
        ("Usuarios", len(estadisticas["conteo_usuarios"]), "que hicieron consultas"),
    ])

    consola.subtitulo("Consultas por ciudad (datos del gráfico de barras)")
    consola.grafico_barras(estadisticas["conteo_ciudades"].most_common())

    consola.subtitulo("Condiciones climáticas (datos del gráfico de torta)")
    total = estadisticas["total"]
    consola.grafico_barras(
        [(condicion.capitalize(), cantidad * 100 / total)
         for condicion, cantidad in estadisticas["conteo_condiciones"].most_common()],
        formato="{:.1f} %",
    )

    # Asegurar que el CSV esté actualizado: se escribe en cada consulta, acá lo confirmamos
    consola.subtitulo("Archivo de datos para gráficos")
    consola.exito(f"historial_global.csv actualizado: {estadisticas['total']} registros válidos.")
    consola.info(f"Ubicación: {config.ARCHIVO_HISTORIAL}")

    # Exportar el historial completo a Excel con los 3 gráficos
    consola.subtitulo("Exportar historial completo")
    if consola.confirmar("¿Generar el Excel con los 3 gráficos y abrirlo?"):
        generar_y_abrir_excel(registros)

    if consola.confirmar("¿Exportar también una copia CSV (solo datos, sin gráficos) con separador ';'?"):
        try:
            ruta = exportar_para_excel(registros)
            consola.exito(f"Copia exportada en: {ruta}")
        except OSError as e:
            consola.error(f"No se pudo exportar la copia: {e}")


def generar_y_abrir_excel(registros):
    """Pide la ciudad del gráfico de líneas, genera el Excel y lo abre."""
    import excel_graficos  # import local: la app funciona aunque falte openpyxl

    ciudades = sorted({r["Ciudad"] for r in registros})
    consola.info(f"Ciudades disponibles: {', '.join(ciudades)}")
    ciudad = consola.pedir_texto("Ciudad para el gráfico de líneas (Enter = la más consultada): ",
                                 permitir_vacio=True)
    try:
        ruta, ciudad_usada = excel_graficos.generar_excel(registros, ciudad or None)
    except (RuntimeError, OSError) as e:
        consola.error(f"No se pudo generar el Excel: {e}")
        return
    if ciudad and consola.normalizar(ciudad) != consola.normalizar(ciudad_usada):
        consola.aviso(f"No hay consultas de '{ciudad}'. Se usó {ciudad_usada}.")
    consola.exito(f"Excel generado: {ruta}")
    consola.info(f"Gráfico de líneas: {ciudad_usada}. Hojas: Resumen (gráficos), Tablas y Datos.")
    if excel_graficos.abrir_archivo(ruta):
        consola.info("Abriendo el archivo en Excel...")
    else:
        consola.info("Abrilo desde la carpeta del proyecto con doble clic.")
