"""
consola.py - Interfaz de consola: entrada y salida con estilo (diseño "Glaciar").

Todas las pantallas de la app usan las funciones de este módulo, así que
cambiar algo acá (colores, íconos, anchos) cambia el aspecto de TODA la app.

Diseño "Glaciar":
  * Paleta de azules helados y blanco sobre fondo oscuro.
  * Barra de estado arriba (nombre de la app, fecha y hora) y logo grande.
  * Títulos con una línea en degradé de blanco a azul.
  * Menús en una tabla: número, opción y una breve descripción.
  * El clima se muestra en un panel con termómetro de frío a calor.
  * Mensajes con íconos: ✔ éxito, ▲ aviso, ✖ error.

Para el diseño se usa la librería `rich`. Si no está instalada, la app
funciona igual con un formato de texto simple.

Centralizar la entrada de datos acá también permite validar SIEMPRE lo que
escribe el usuario (entrada vacía, opción inexistente, etc.).
"""

import getpass
import os
import unicodedata
import warnings
from datetime import datetime

# ---------------------------------------------------------------------------
# Paleta "Glaciar" (modificar acá para cambiar el aspecto de toda la app)
# ---------------------------------------------------------------------------
CELESTE = "#38BDF8"        # acento principal
AGUA = "#A5F3FC"           # acento secundario
TURQUESA = "#5EEAD4"       # éxito
CREMA = "#FDE68A"          # aviso
ROSADO = "#FDA4AF"         # error
GRIS = "#94A3B8"           # textos secundarios
AZUL_NOCHE = "#082F49"     # texto sobre fondos de color
AZUL_ESTADO = "#0C4A6E"    # barra de estado
AZUL_LINEA = "#1E5A80"     # bordes y líneas
AZUL_FILA = "#0B2538"      # filas alternadas de las tablas
DEGRADE = ["#F0F9FF", "#BAE6FD", "#7DD3FC", "#38BDF8", "#0EA5E9"]   # de blanco a azul
COLORES = ["#38BDF8", "#7DD3FC", "#5EEAD4", "#A5B4FC", "#BAE6FD", "#67E8F9"]
ANCHO = 80                 # ancho máximo de la interfaz

# Nombres que usan otros módulos
NARANJA = CELESTE
VERDE = TURQUESA
AMARILLO = CREMA
ROJO = ROSADO

try:
    from rich import box
    from rich.columns import Columns
    from rich.console import Console, Group
    from rich.markup import escape
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text

    RICH = True
    consola = Console(highlight=False)
except ImportError:  # sin rich: formato simple
    RICH = False
    consola = None

    def escape(texto):
        return texto


def _ancho():
    if RICH:
        return min(ANCHO, consola.width - 2)
    return ANCHO


def _margen(largo):
    """Espacios para centrar un texto de `largo` caracteres."""
    return " " * max(0, (_ancho() - largo) // 2)


def _color_degrade(posicion, total):
    return DEGRADE[min(len(DEGRADE) - 1, posicion * len(DEGRADE) // max(1, total))]


# ---------------------------------------------------------------------------
# Logo grande (2 líneas dibujadas con medios bloques)
# ---------------------------------------------------------------------------
_LETRAS = {
    "G": ("█▀▀", "█▄█"), "U": ("█ █", "█▄█"), "A": ("█▀█", "█▀█"), "R": ("█▀█", "█▀▄"),
    "D": ("█▀▄", "█▄▀"), "I": ("█", "█"), "N": ("█▄ █", "█ ▀█"), "C": ("█▀▀", "█▄▄"),
    "L": ("█  ", "█▄▄"), "M": ("█▀▄▀█", "█ ▀ █"), " ": ("  ", "  "),
}


def _logo(palabra="GUARDIAN CLIMA"):
    """Devuelve las 2 líneas del logo, con degradé de blanco a azul."""
    filas = [Text(), Text()]
    total = len(palabra.replace(" ", ""))
    indice = 0
    for caracter in palabra:
        color = None
        if caracter != " ":
            color = _color_degrade(indice, total)
            indice += 1
        for fila in range(2):
            filas[fila].append(_LETRAS[caracter][fila] + " ", style=f"bold {color}" if color else None)
    return [Text(_margen(len(filas[0].plain))) + fila for fila in filas]


# ---------------------------------------------------------------------------
# Salida
# ---------------------------------------------------------------------------
def limpiar():
    """Limpia la pantalla (para que cada menú se vea prolijo)."""
    if RICH:
        consola.clear()
    else:
        os.system("cls" if os.name == "nt" else "clear")


def banner():
    """Encabezado: barra de estado, logo grande y lema."""
    if not RICH:
        titulo("GUARDIANCLIMA ITBA")
        return
    ancho = _ancho()
    izquierda = " ❄ GUARDIANCLIMA · ITBA "
    derecha = datetime.now().strftime(" %d/%m/%Y  %H:%M ")
    consola.print(Text(izquierda.ljust(ancho - len(derecha)) + derecha, style=f"bold white on {AZUL_ESTADO}"))
    consola.print()
    for fila in _logo():
        consola.print(fila)
    consola.print()
    etiqueta = " I T B A "
    consola.print(Text(_margen(len(etiqueta))) + Text(etiqueta, style=f"bold {AZUL_NOCHE} on {CELESTE}"))
    lema = "clima · historial · estadísticas · consejos con IA"
    consola.print(Text(_margen(len(lema)) + lema, style=f"italic {GRIS}"))
    consola.print(Text("─" * ancho, style=AZUL_LINEA))


def titulo(texto):
    """Encabezado de cada pantalla: título y línea en degradé."""
    if not RICH:
        print("\n" + "=" * ANCHO + "\n" + texto.center(ANCHO) + "\n" + "=" * ANCHO)
        return
    ancho = _ancho()
    consola.print()
    consola.print(Text(f" ❄  {texto.upper()}", style=f"bold {CELESTE}"))
    linea = Text(" ")
    for i in range(ancho - 1):
        linea.append("─", style=_color_degrade(i, ancho - 1))
    consola.print(linea)


def subtitulo(texto):
    if RICH:
        consola.print()
        consola.print(f"  [bold {AGUA}]▸ {escape(texto.upper())}[/]")
    else:
        print(f"\n--- {texto} ".ljust(ANCHO, "-"))


def info(texto):
    if RICH:
        consola.print(f"  [{AZUL_LINEA}]│[/] {escape(texto)}")
    else:
        print(f"  {texto}")


def exito(texto):
    if RICH:
        consola.print(f"  [bold {TURQUESA}]✔[/]  [{TURQUESA}]{escape(texto)}[/]")
    else:
        print(f"  [OK] {texto}")


def aviso(texto):
    if RICH:
        consola.print(f"  [bold {CREMA}]▲[/]  [{CREMA}]{escape(texto)}[/]")
    else:
        print(f"  [!] {texto}")


def error(texto):
    if RICH:
        consola.print(f"  [bold {ROSADO}]✖[/]  [{ROSADO}]{escape(texto)}[/]")
    else:
        print(f"  [ERROR] {texto}")


def lista(items, simbolo="•", color=None):
    """Lista con viñetas (color opcional). Las líneas largas quedan alineadas."""
    if RICH:
        grilla = Table.grid(padding=(0, 1))
        grilla.add_column(width=5, justify="right")
        grilla.add_column(max_width=_ancho() - 8)
        for item in items:
            grilla.add_row(f"[{color or AGUA}]{simbolo}[/]", escape(item))
        consola.print(grilla)
    else:
        for item in items:
            print(f"      {simbolo} {item}")


def tarjeta(titulo_tarjeta, lineas, color=None):
    """Recuadro redondeado con título (ej. el consejo de la IA)."""
    color = color or AGUA
    if RICH:
        cuerpo = Text("\n".join(lineas))
        consola.print(Panel(cuerpo, title=f"[bold {AZUL_NOCHE} on {color}] {escape(titulo_tarjeta)} [/]",
                            title_align="center", box=box.ROUNDED, border_style=color,
                            width=_ancho(), padding=(1, 3)))
    else:
        subtitulo(titulo_tarjeta)
        for linea in lineas:
            print(f"  {linea}")


def menu(titulo_menu, opciones, encabezado=None):
    """
    Menú en forma de tabla: número, opción y descripción.
    `opciones` es una lista de tuplas (tecla, texto) o (tecla, texto, descripción).
    `encabezado` es un texto opcional (ej. el usuario logueado).
    """
    titulo(titulo_menu)
    if not RICH:
        if encabezado:
            info(encabezado)
        for opcion in opciones:
            info(f"{opcion[0]}. {opcion[1]}")
        return

    if encabezado:
        consola.print(f"  [{GRIS}]{escape(encabezado)}[/]")
    tabla = Table(box=box.ROUNDED, show_header=False, border_style=AZUL_LINEA, width=_ancho(),
                  padding=(0, 1), show_lines=True)
    tabla.add_column(width=5, justify="center")
    tabla.add_column(width=17)
    tabla.add_column(ratio=1)
    for i, opcion in enumerate(opciones):
        color = COLORES[i % len(COLORES)]
        tabla.add_row(Text(f" {opcion[0]} ", style=f"bold {AZUL_NOCHE} on {color}"),
                      Text(opcion[1], style=f"bold {color}"),
                      Text(opcion[2] if len(opcion) > 2 else "", style=GRIS))
    consola.print(tabla)


def indicadores(items):
    """
    Fila de tarjetas pequeñas con un indicador cada una.
    `items` es una lista de tuplas (título, valor) o (título, valor, detalle).
    """
    if not RICH:
        for item in items:
            detalle = f" ({item[2]})" if len(item) > 2 and item[2] else ""
            info(f"{item[0]}: {item[1]}{detalle}")
        return
    por_fila = 3 if len(items) != 4 else 2
    ancho_tarjeta = (_ancho() - 2 * por_fila) // por_fila
    tarjetas = []
    for i, item in enumerate(items):
        color = COLORES[i % len(COLORES)]
        contenido = Text(justify="center")
        contenido.append(f"{item[0].upper()}\n", style=GRIS)
        contenido.append(str(item[1]), style=f"bold {color}")
        if len(item) > 2 and item[2]:
            contenido.append(f"\n{item[2]}", style=f"italic {GRIS}")
        tarjetas.append(Panel(contenido, box=box.ROUNDED, border_style=color, width=ancho_tarjeta))
    consola.print(Columns(tarjetas, padding=(0, 1)), width=_ancho())


def imprimir_tabla(encabezados, filas, titulo_tabla=None):
    """Tabla con encabezado celeste y filas alternadas."""
    if RICH:
        tabla = Table(title=titulo_tabla, box=box.ROUNDED, border_style=AZUL_LINEA,
                      header_style=f"bold {AZUL_NOCHE} on {AGUA}",
                      row_styles=["", f"on {AZUL_FILA}"], title_style=f"bold {CELESTE}")
        for encabezado in encabezados:
            tabla.add_column(str(encabezado))
        for fila in filas:
            tabla.add_row(*(escape(str(c)) for c in fila))
        consola.print(tabla)
        return
    anchos = [len(str(e)) for e in encabezados]
    for fila in filas:
        for i, celda in enumerate(fila):
            anchos[i] = max(anchos[i], len(str(celda)))
    print("  " + " | ".join(str(e).ljust(anchos[i]) for i, e in enumerate(encabezados)))
    print("  " + "-+-".join("-" * a for a in anchos))
    for fila in filas:
        print("  " + " | ".join(str(c).ljust(anchos[i]) for i, c in enumerate(fila)))


def grafico_barras(pares, formato="{:.0f}", largo=26):
    """
    Gráfico de barras horizontal en la consola.
    `pares` es una lista de (etiqueta, valor), ya ordenada.
    """
    if not pares:
        return
    maximo = max(v for _, v in pares) or 1
    ancho_etiqueta = min(22, max(len(str(e)) for e, _ in pares))
    for i, (etiqueta, valor) in enumerate(pares):
        llenos = max(1, round(valor / maximo * largo)) if valor else 0
        texto_etiqueta = str(etiqueta)[:ancho_etiqueta].ljust(ancho_etiqueta)
        if RICH:
            color = COLORES[i % len(COLORES)]
            consola.print(f"    {escape(texto_etiqueta)}  [{color}]{'█' * llenos}[/][{AZUL_LINEA}]{'·' * (largo - llenos)}[/]"
                          f"  [bold {color}]{formato.format(valor)}[/]")
        else:
            print(f"    {texto_etiqueta}  {'#' * llenos}{'.' * (largo - llenos)} {formato.format(valor)}")


def _termometro(temperatura, minimo=-10, maximo=45, largo=40):
    """Barra de frío a calor con un marcador en la temperatura actual."""
    colores = ["#60A5FA", "#38BDF8", "#22D3EE", "#34D399", "#A3E635", "#FBBF24", "#FB923C", "#F87171"]
    posicion = round((min(max(temperatura, minimo), maximo) - minimo) / (maximo - minimo) * (largo - 1))
    barra = Text("frío ", style=GRIS)
    for i in range(largo):
        color = colores[i * len(colores) // largo]
        barra.append("●" if i == posicion else "━", style="bold white" if i == posicion else color)
    barra.append(" calor", style=GRIS)
    return barra


def mostrar_clima_tarjeta(clima, icono):
    """Panel del clima: temperatura destacada, termómetro y datos en dos columnas."""
    lugar = f"{clima['ciudad']}, {clima['pais']}" if clima.get("pais") else clima["ciudad"]
    if not RICH:
        subtitulo(f"Clima actual en {lugar}")
        info(f"{clima['descripcion'].capitalize()} - {clima['temperatura']} °C")
        info(f"Sensación térmica: {clima['sensacion']} °C | Mín/Máx: {clima['minima']}/{clima['maxima']} °C")
        info(f"Humedad: {clima['humedad']} % | Viento: {clima['viento_kmh']} km/h")
        info(f"Consultado el {clima['fecha_hora']}")
        return

    datos = [
        ("Sensación", f"{clima['sensacion']} °C"),
        ("Humedad", f"{clima['humedad']} %"),
        ("Viento", f"{clima['viento_kmh']} km/h"),
        ("Mín / Máx", f"{clima['minima']} / {clima['maxima']} °C"),
    ]
    if clima.get("presion") is not None:
        datos.append(("Presión", f"{clima['presion']} hPa"))
    if clima.get("nubosidad") is not None:
        datos.append(("Nubosidad", f"{clima['nubosidad']} %"))

    principal = Text()
    principal.append(f" {icono}  ", style="bold")
    principal.append(f"{clima['temperatura']} °C", style=f"bold {CELESTE}")
    principal.append(f"   {clima['descripcion'].capitalize()}", style="bold white")

    grilla = Table.grid(padding=(0, 2), expand=True)
    for _ in range(2):
        grilla.add_column(style=GRIS, width=12)
        grilla.add_column(style=f"bold {AGUA}")
    for i in range(0, len(datos), 2):
        fila = []
        for etiqueta, valor in datos[i:i + 2]:
            fila += [etiqueta, valor]
        grilla.add_row(*fila)

    pie = Text(f"Consultado el {clima['fecha_hora']}", style=f"italic {GRIS}", justify="right")
    consola.print()
    consola.print(Panel(Group(principal, Text(), Text(" ") + _termometro(clima["temperatura"]), Text(),
                              grilla, Text(), pie),
                        title=f"[bold {AZUL_NOCHE} on {CELESTE}] 📍 {escape(lugar)} [/]",
                        title_align="left", box=box.ROUNDED, border_style=CELESTE,
                        width=_ancho(), padding=(1, 2)))


# ---------------------------------------------------------------------------
# Entrada
# ---------------------------------------------------------------------------
def _prompt(mensaje):
    """Muestra el texto de una pregunta (sin salto de línea)."""
    if RICH:
        consola.print(f"  [bold {CELESTE}]›[/] [white]{escape(mensaje)}[/]", end="")
    else:
        print(f"  {mensaje}", end="")


def pedir_texto(mensaje, permitir_vacio=False):
    """Pide un texto por consola. Repite la pregunta si queda vacío."""
    while True:
        _prompt(mensaje)
        valor = input().strip()
        if valor or permitir_vacio:
            return valor
        aviso("No ingresaste nada. Intentá de nuevo.")


def pedir_contrasena(mensaje):
    """
    Pide una contraseña sin mostrarla en pantalla (getpass).
    Algunos entornos (por ejemplo IDLE) no pueden ocultarla: en ese caso
    getpass la muestra igual y nosotros silenciamos la advertencia técnica.
    """
    _prompt(mensaje)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            return getpass.getpass("")
        except Exception:
            return input()


def pedir_opcion(mensaje, opciones_validas):
    """Pide una opción hasta que el usuario elija una de las válidas."""
    while True:
        _prompt(mensaje)
        valor = input().strip()
        if valor in opciones_validas:
            return valor
        aviso(f"Opción inválida. Elegí una de: {', '.join(opciones_validas)}.")


def confirmar(mensaje):
    """Pregunta sí/no. Devuelve True si responde s/si."""
    respuesta = pedir_opcion(f"{mensaje} (s/n): ", ["s", "n", "S", "N", "si", "no", "SI", "NO"])
    return respuesta.lower() in ("s", "si")


def pausa(mensaje="Enter para volver al menú"):
    """Espera un Enter para que el usuario alcance a leer lo que está en pantalla."""
    if RICH:
        consola.print()
        consola.print(f"  [{GRIS}]⏎  {escape(mensaje)}[/]", end="")
        input()
    else:
        input(f"\n  {mensaje}...")


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def normalizar(texto):
    """
    Normaliza un texto para comparar: minúsculas, sin tildes y sin espacios
    extra. Así "Córdoba", "cordoba" y "  CORDOBA " se consideran la misma ciudad.
    """
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return " ".join(texto.lower().split())
