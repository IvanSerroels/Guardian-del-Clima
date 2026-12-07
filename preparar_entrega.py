"""
preparar_entrega.py - Arma el .zip de entrega SIN las API keys.

La consigna pide no incluir nunca las keys reales en la entrega. Este script
crea "GuardianClima_entrega.zip" (en la carpeta de arriba del proyecto) con
todos los archivos del proyecto EXCEPTO:
  * .env (las claves reales)
  * __pycache__, .venv y archivos .pyc
  * las copias temporales (historial_para_excel_*.csv, respaldos del historial, Excel con fecha)

Antes de cerrar el zip verifica que ninguna clave real del .env aparezca en
los archivos incluidos. El video y el PDF/Excel definitivos también pueden ir
en el zip si están en la carpeta del proyecto.

Uso:
    python preparar_entrega.py
"""

import fnmatch
import os
import sys
import zipfile

import config

NOMBRE_ZIP = "GuardianClima_entrega.zip"
EXCLUIR_CARPETAS = {"__pycache__", ".venv", "venv", ".git"}
EXCLUIR_ARCHIVOS = [".env", "*.pyc", "historial_para_excel_*.csv", "historial_global_respaldo_*.csv", "graficos_guardianclima_*.xlsx", "*.zip"]


def leer_claves_reales():
    """Devuelve los valores reales de las keys del .env (para verificar que no se filtren)."""
    claves = []
    if os.path.exists(config.ARCHIVO_ENV):
        with open(config.ARCHIVO_ENV, encoding="utf-8-sig") as archivo:
            for linea in archivo:
                if "=" in linea and "API_KEY" in linea:
                    valor = linea.split("=", 1)[1].strip().strip('"').strip("'")
                    if len(valor) >= 10 and not valor.lower().startswith("tu_"):
                        claves.append(valor)
    return claves


def excluido(nombre):
    return any(fnmatch.fnmatch(nombre, patron) for patron in EXCLUIR_ARCHIVOS)


def main():
    base = config.CARPETA_BASE
    destino = os.path.join(os.path.dirname(base), NOMBRE_ZIP)
    claves = leer_claves_reales()
    incluidos = []

    for carpeta, subcarpetas, archivos in os.walk(base):
        subcarpetas[:] = [c for c in subcarpetas if c not in EXCLUIR_CARPETAS]
        for nombre in archivos:
            if not excluido(nombre):
                incluidos.append(os.path.join(carpeta, nombre))

    # Verificación de seguridad: ninguna clave real dentro de los archivos
    for ruta in incluidos:
        with open(ruta, "rb") as archivo:
            contenido = archivo.read()
        for clave in claves:
            if clave.encode() in contenido:
                print(f"ATENCIÓN: {os.path.relpath(ruta, base)} contiene una API key real. "
                      "Sacala de ese archivo y volvé a ejecutar. No se creó el zip.")
                return 1

    try:
        with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as zip_entrega:
            for ruta in sorted(incluidos):
                relativa = os.path.relpath(ruta, base)
                zip_entrega.write(ruta, os.path.join("GuardianClima", relativa))
                print(f"  + {relativa}")
    except OSError as e:
        print(f"No se pudo crear el zip ({e}). Si está abierto en otro programa, cerralo y reintentá.")
        return 1

    print(f"\nListo: {destino}")
    print(f"{len(incluidos)} archivos. El .env con tus claves NO se incluyó.")
    if not os.path.exists(os.path.join(base, "graficos_guardianclima.xlsx")):
        print("Aviso: falta graficos_guardianclima.xlsx (generalo con la opción 3 de la app "
              "o la opción 2 del Centro de control).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
