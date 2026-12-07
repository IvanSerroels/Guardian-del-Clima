"""
excel_graficos.py - Genera el Excel con los 3 gráficos a partir de historial_global.csv.

Lo usa la opción 3 del Menú Principal y también el script generar_excel_graficos.py.

El libro tiene 3 hojas:
  * Resumen : indicadores clave + los 3 gráficos (barras, líneas y torta).
  * Tablas  : las tablas resumidas que alimentan cada gráfico.
  * Datos   : el historial completo como tabla de Excel (con filtros).

Los gráficos son NATIVOS de Excel (se pueden editar) y los números se guardan
como números, no como texto (el problema típico al abrir un CSV en Excel).
"""

import os
from collections import Counter
from datetime import datetime

import config
import consola

try:
    from openpyxl import Workbook
    from openpyxl.chart import BarChart, LineChart, PieChart, Reference
    from openpyxl.chart.label import DataLabelList
    from openpyxl.chart.series import DataPoint
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.worksheet.table import Table, TableStyleInfo

    OPENPYXL_DISPONIBLE = True
except ImportError:
    OPENPYXL_DISPONIBLE = False

ARCHIVO_EXCEL = os.path.join(config.CARPETA_BASE, "graficos_guardianclima.xlsx")

# Paleta "Glaciar" (la misma de la consola): azul hielo sobre azul profundo
ACENTO = "0EA5E9"        # celeste glaciar (barras, líneas, bordes)
ACENTO_CLARO = "7DD3FC"
AZUL_PROFUNDO = "0C4A6E"  # banda de título y encabezados
GRIS_OSCURO = "1E3A4C"    # textos
GRIS_CLARO = "F0F9FF"     # filas alternadas (blanco hielo)
BLANCO = "FFFFFF"
COLORES_TORTA = ["0EA5E9", "0C4A6E", "7DD3FC", "14B8A6", "A5B4FC", "38BDF8", "5EEAD4", "075985", "BAE6FD", "94A3B8"]

FUENTE = "Calibri"
ANCHO_TARJETA = 3


def _etiquetas(valor=False, porcentaje=False):
    """Etiquetas de datos que muestran SOLO el valor o el porcentaje."""
    etiquetas = DataLabelList()
    etiquetas.showVal = valor
    etiquetas.showPercent = porcentaje
    etiquetas.showSerName = False
    etiquetas.showCatName = False
    etiquetas.showLegendKey = False
    etiquetas.showLeaderLines = False
    return etiquetas


def _estilo(celda, tamano=11, negrita=False, color=GRIS_OSCURO, fondo=None, alineacion="left"):
    celda.font = Font(name=FUENTE, size=tamano, bold=negrita, color=color)
    if fondo:
        celda.fill = PatternFill("solid", fgColor=fondo)
    celda.alignment = Alignment(horizontal=alineacion, vertical="center", wrap_text=True)


def _encabezado_tabla(hoja, fila, columna, textos):
    for i, texto in enumerate(textos):
        celda = hoja.cell(row=fila, column=columna + i, value=texto)
        _estilo(celda, negrita=True, color=BLANCO, fondo=AZUL_PROFUNDO, alineacion="center")


def _tarjeta(hoja, fila, columna, titulo, valor, detalle=""):
    """Dibuja una 'tarjeta' de indicador de 3 columnas de ancho y 3 filas de alto."""
    borde = Side(style="thin", color="BAE6FD")
    for f in range(fila, fila + 3):
        for c in range(columna, columna + ANCHO_TARJETA):
            celda = hoja.cell(row=f, column=c)
            celda.fill = PatternFill("solid", fgColor=BLANCO)
            celda.border = Border(
                left=Side(style="thick", color=ACENTO) if c == columna else borde,
                right=borde if c == columna + ANCHO_TARJETA - 1 else None,
                top=borde if f == fila else None,
                bottom=borde if f == fila + 2 else None,
            )
    for f, texto, tamano, negrita, color in (
        (fila, titulo.upper(), 9, True, "64748B"),
        (fila + 1, valor, 18, True, AZUL_PROFUNDO),
        (fila + 2, detalle, 9, False, "64748B"),
    ):
        hoja.merge_cells(start_row=f, start_column=columna, end_row=f, end_column=columna + ANCHO_TARJETA - 1)
        celda = hoja.cell(row=f, column=columna, value=texto)
        _estilo(celda, tamano=tamano, negrita=negrita, color=color, alineacion="left")
        celda.alignment = Alignment(horizontal="left", vertical="center", indent=1)


def _ancho_columnas(hoja, anchos):
    for letra, ancho in anchos.items():
        hoja.column_dimensions[letra].width = ancho


def elegir_ciudad_linea(registros, ciudad=None):
    """Devuelve la ciudad para el gráfico de líneas: la pedida (si existe) o la más consultada."""
    conteo = Counter(r["Ciudad"] for r in registros)
    if ciudad:
        buscada = consola.normalizar(ciudad)
        for nombre in conteo:
            if consola.normalizar(nombre) == buscada:
                return nombre
    return conteo.most_common(1)[0][0]


def generar_excel(registros, ciudad_linea=None, ruta=ARCHIVO_EXCEL):
    """
    Crea el Excel. Devuelve (ruta_guardada, ciudad_usada_en_lineas).
    Si el archivo está abierto en Excel, lo guarda con otro nombre.
    Lanza RuntimeError con un mensaje claro si no se puede generar.
    """
    if not OPENPYXL_DISPONIBLE:
        raise RuntimeError("Falta la librería openpyxl. Instalala con: pip install openpyxl")
    if not registros:
        raise RuntimeError("El historial está vacío: primero hacé consultas de clima (opción 1).")

    registros = sorted(registros, key=lambda r: r.get("Fecha_Hora", ""))
    ciudad_linea = elegir_ciudad_linea(registros, ciudad_linea)
    conteo_ciudades = Counter(r["Ciudad"] for r in registros).most_common()
    conteo_condiciones = Counter(r["Condicion_Clima"] for r in registros).most_common()
    serie_temperatura = [r for r in registros if r["Ciudad"] == ciudad_linea]
    total = len(registros)
    temperaturas = [r["Temperatura_C"] for r in registros]
    promedio = sum(temperaturas) / total
    maximo_ciudad = conteo_ciudades[0][1]
    ciudades_top = ", ".join(c for c, n in conteo_ciudades if n == maximo_ciudad)
    usuarios = len({r["NombreDeUsuario"].lower() for r in registros})

    libro = Workbook()

    # ------------------------------------------------------------------
    # Hoja "Tablas": datos resumidos que alimentan los gráficos
    # ------------------------------------------------------------------
    tablas = libro.active
    tablas.title = "Tablas"
    tablas.sheet_view.showGridLines = False

    # Tabla 1: consultas por ciudad (A-B)
    _estilo(tablas.cell(row=1, column=1, value="Consultas por ciudad"), 12, True, ACENTO)
    _encabezado_tabla(tablas, 2, 1, ["Ciudad", "Consultas"])
    for i, (ciudad, cantidad) in enumerate(conteo_ciudades, start=3):
        tablas.cell(row=i, column=1, value=ciudad)
        tablas.cell(row=i, column=2, value=cantidad)
    fin_ciudades = 2 + len(conteo_ciudades)

    # Tabla 2: temperatura de una ciudad en el tiempo (D-E)
    _estilo(tablas.cell(row=1, column=4, value=f"Temperatura en {ciudad_linea}"), 12, True, ACENTO)
    _encabezado_tabla(tablas, 2, 4, ["Fecha y hora", "Temperatura (°C)"])
    for i, r in enumerate(serie_temperatura, start=3):
        try:
            etiqueta = datetime.strptime(r["Fecha_Hora"], config.FORMATO_FECHA_HORA).strftime("%d/%m %H:%M")
        except (ValueError, TypeError):
            etiqueta = r.get("Fecha_Hora", "")
        tablas.cell(row=i, column=4, value=etiqueta)
        celda = tablas.cell(row=i, column=5, value=r["Temperatura_C"])
        celda.number_format = "0.0"
    fin_temperatura = 2 + len(serie_temperatura)

    # Tabla 3: condiciones climáticas (G-I)
    _estilo(tablas.cell(row=1, column=7, value="Condiciones climáticas"), 12, True, ACENTO)
    _encabezado_tabla(tablas, 2, 7, ["Condición", "Cantidad", "Porcentaje"])
    for i, (condicion, cantidad) in enumerate(conteo_condiciones, start=3):
        tablas.cell(row=i, column=7, value=condicion.capitalize())
        tablas.cell(row=i, column=8, value=cantidad)
        celda = tablas.cell(row=i, column=9, value=cantidad / total)
        celda.number_format = "0.0%"
    fin_condiciones = 2 + len(conteo_condiciones)

    # Filas alternadas para que se lean mejor
    for columna_inicio, columna_fin, fin in ((1, 2, fin_ciudades), (4, 5, fin_temperatura), (7, 9, fin_condiciones)):
        for fila in range(3, fin + 1):
            for columna in range(columna_inicio, columna_fin + 1):
                celda = tablas.cell(row=fila, column=columna)
                celda.font = Font(name=FUENTE, color=GRIS_OSCURO)
                if fila % 2 == 0:
                    celda.fill = PatternFill("solid", fgColor=GRIS_CLARO)
    _ancho_columnas(tablas, {"A": 24, "B": 12, "C": 3, "D": 16, "E": 18, "F": 3, "G": 26, "H": 12, "I": 13})

    # ------------------------------------------------------------------
    # Hoja "Resumen": indicadores + gráficos (primera hoja del libro)
    # ------------------------------------------------------------------
    resumen = libro.create_sheet("Resumen", 0)
    resumen.sheet_view.showGridLines = False
    _ancho_columnas(resumen, {letra: 13 for letra in "ABCDEFGHIJKLMNOP"})
    resumen.column_dimensions["A"].width = 2

    # Banda de título
    for columna in range(1, 17):
        for fila in (1, 2, 3):
            resumen.cell(row=fila, column=columna).fill = PatternFill("solid", fgColor=AZUL_PROFUNDO)
    resumen.row_dimensions[2].height = 30
    titulo = resumen.cell(row=2, column=2, value="GuardianClima ITBA · Estadísticas de uso")
    titulo.font = Font(name=FUENTE, size=20, bold=True, color=BLANCO)
    subtitulo = resumen.cell(
        row=3, column=2,
        value=f"Fuente: historial_global.csv · Generado el {datetime.now().strftime('%d/%m/%Y %H:%M')} · Grupo {config.NOMBRE_GRUPO}",
    )
    subtitulo.font = Font(name=FUENTE, size=10, color="BAE6FD")
    for columna in range(1, 17):
        resumen.cell(row=4, column=columna).fill = PatternFill("solid", fgColor=ACENTO)
    resumen.row_dimensions[4].height = 4

    # Tarjetas de indicadores (fila 6 a 8)
    _tarjeta(resumen, 6, 2, "Total de consultas", total, "todos los usuarios")
    _tarjeta(resumen, 6, 6, "Ciudad más consultada", ciudades_top, f"{maximo_ciudad} consultas")
    _tarjeta(resumen, 6, 10, "Temperatura promedio", f"{promedio:.1f} °C",
             f"mín {min(temperaturas):.1f} °C · máx {max(temperaturas):.1f} °C")
    _tarjeta(resumen, 6, 14, "Usuarios", usuarios, f"{len(conteo_ciudades)} ciudades distintas")
    for fila in (6, 7, 8):
        resumen.row_dimensions[fila].height = 22 if fila != 7 else 30

    # Gráfico 1: barras
    barras = BarChart()
    barras.type = "col"
    barras.style = 10
    barras.title = "Consultas por ciudad"
    barras.y_axis.majorGridlines = None
    barras.add_data(Reference(tablas, min_col=2, min_row=2, max_row=fin_ciudades), titles_from_data=True)
    barras.set_categories(Reference(tablas, min_col=1, min_row=3, max_row=fin_ciudades))
    barras.series[0].graphicalProperties.solidFill = ACENTO
    barras.series[0].graphicalProperties.line.solidFill = ACENTO
    barras.dataLabels = _etiquetas(valor=True)
    barras.legend = None
    barras.x_axis.delete = False
    barras.y_axis.delete = False
    barras.width, barras.height = 17.6, 9
    barras.title.overlay = False
    resumen.add_chart(barras, "B10")

    # Gráfico 2: torta
    torta = PieChart()
    torta.title = "Condiciones climáticas"
    torta.add_data(Reference(tablas, min_col=8, min_row=2, max_row=fin_condiciones), titles_from_data=True)
    torta.set_categories(Reference(tablas, min_col=7, min_row=3, max_row=fin_condiciones))
    for i in range(len(conteo_condiciones)):
        punto = DataPoint(idx=i)
        punto.graphicalProperties.solidFill = COLORES_TORTA[i % len(COLORES_TORTA)]
        punto.graphicalProperties.line.solidFill = BLANCO
        torta.series[0].dPt.append(punto)
    torta.dataLabels = _etiquetas(porcentaje=True)
    torta.legend.position = "r"
    torta.width, torta.height = 20.1, 9
    torta.title.overlay = False
    resumen.add_chart(torta, "I10")

    # Gráfico 3: líneas (ancho completo)
    lineas = LineChart()
    lineas.title = f"Evolución de la temperatura en {ciudad_linea} (°C)"
    lineas.add_data(Reference(tablas, min_col=5, min_row=2, max_row=fin_temperatura), titles_from_data=True)
    lineas.set_categories(Reference(tablas, min_col=4, min_row=3, max_row=fin_temperatura))
    serie = lineas.series[0]
    serie.graphicalProperties.line.solidFill = ACENTO
    serie.graphicalProperties.line.width = 28000
    serie.marker.symbol = "circle"
    serie.marker.size = 7
    serie.marker.graphicalProperties.solidFill = AZUL_PROFUNDO
    serie.marker.graphicalProperties.line.solidFill = BLANCO
    serie.smooth = False
    lineas.legend = None
    lineas.x_axis.delete = False
    lineas.y_axis.delete = False
    lineas.width, lineas.height = 38.6, 9
    lineas.title.overlay = False
    resumen.add_chart(lineas, "B29")

    # ------------------------------------------------------------------
    # Hoja "Datos": historial completo como tabla de Excel
    # ------------------------------------------------------------------
    datos = libro.create_sheet("Datos")
    datos.append(config.CAMPOS_HISTORIAL)
    for r in registros:
        try:
            fecha = datetime.strptime(r["Fecha_Hora"], config.FORMATO_FECHA_HORA)
        except (ValueError, TypeError):
            fecha = r.get("Fecha_Hora")
        datos.append([r["NombreDeUsuario"], r["Ciudad"], fecha, r["Temperatura_C"],
                      r["Condicion_Clima"], r["Humedad_Porcentaje"], r["Viento_kmh"]])
    for fila in datos.iter_rows(min_row=2):
        fila[2].number_format = "dd/mm/yyyy hh:mm:ss"
        fila[3].number_format = "0.0"
        fila[6].number_format = "0.0"
    tabla = Table(displayName="Historial", ref=f"A1:G{len(registros) + 1}")
    tabla.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    datos.add_table(tabla)
    datos.freeze_panes = "A2"
    _ancho_columnas(datos, {"A": 18, "B": 22, "C": 21, "D": 15, "E": 24, "F": 20, "G": 13})

    libro.active = 0

    # Guardar (si el archivo está abierto en Excel, se guarda con otro nombre)
    try:
        libro.save(ruta)
    except PermissionError:
        base, extension = os.path.splitext(ruta)
        ruta = f"{base}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{extension}"
        libro.save(ruta)
    return ruta, ciudad_linea


def abrir_archivo(ruta):
    """Abre el archivo con el programa predeterminado (Excel). Devuelve True si pudo."""
    try:
        if hasattr(os, "startfile"):  # Windows
            os.startfile(ruta)
            return True
        import subprocess
        import sys

        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", ruta])
        return True
    except Exception:
        return False
