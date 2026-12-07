"""
consolidar_historial.py - (Extra) Une los historiales de todos los integrantes en uno solo.

La consigna aclara que cada integrante genera su propio historial_global.csv en
su computadora y que para la entrega hay que consolidarlos en un único archivo.
Este script lo hace por código, sin copiar y pegar a mano:

    python consolidar_historial.py historial_ana.csv historial_juan.csv ...

  * Agrega al historial_global.csv de esta carpeta las filas de los archivos indicados.
  * Valida cada fila (columnas, fecha y números) y descarta las dañadas.
  * Elimina filas repetidas (por ejemplo, si un archivo se agrega dos veces).
  * Ordena todo por fecha y hora.
  * Antes de escribir guarda una copia de seguridad del historial actual.

Después se puede generar el Excel con: python generar_excel_graficos.py
"""

import csv
import os
import shutil
import sys
from datetime import datetime

import config
import historial


def leer_filas(ruta):
    """Lee un CSV de historial. Devuelve (filas_validas, descartadas) o lanza OSError/ValueError."""
    with open(ruta, newline="", encoding="utf-8-sig") as archivo:
        lector = csv.DictReader(archivo)
        faltantes = [c for c in config.CAMPOS_HISTORIAL if c not in (lector.fieldnames or [])]
        if faltantes:
            raise ValueError(f"no tiene las columnas {', '.join(faltantes)}")
        validas, descartadas = [], 0
        for fila in lector:
            try:
                datetime.strptime(fila["Fecha_Hora"], config.FORMATO_FECHA_HORA)
                float(fila["Temperatura_C"])
                if not fila["NombreDeUsuario"].strip() or not fila["Ciudad"].strip():
                    raise ValueError
            except (ValueError, TypeError, AttributeError):
                descartadas += 1
                continue
            validas.append({c: (fila.get(c) or "").strip() for c in config.CAMPOS_HISTORIAL})
        return validas, descartadas


def consolidar(rutas):
    historial.asegurar_archivo_historial()
    todas, _ = leer_filas(config.ARCHIVO_HISTORIAL)
    print(f"historial_global.csv actual: {len(todas)} filas válidas.")

    for ruta in rutas:
        if os.path.abspath(ruta) == os.path.abspath(config.ARCHIVO_HISTORIAL):
            continue
        try:
            filas, descartadas = leer_filas(ruta)
        except FileNotFoundError:
            print(f"  [!] No se encontró '{ruta}'. Se omite.")
            continue
        except (OSError, ValueError, csv.Error) as e:
            print(f"  [!] '{ruta}' no es un historial válido ({e}). Se omite.")
            continue
        todas.extend(filas)
        extra = f", {descartadas} dañadas descartadas" if descartadas else ""
        print(f"  + {os.path.basename(ruta)}: {len(filas)} filas{extra}")

    # Quitar repetidas y ordenar por fecha/hora
    vistas, unicas = set(), []
    for fila in todas:
        clave = tuple(fila[c] for c in config.CAMPOS_HISTORIAL)
        if clave not in vistas:
            vistas.add(clave)
            unicas.append(fila)
    unicas.sort(key=lambda f: f["Fecha_Hora"])

    copia = config.ARCHIVO_HISTORIAL.replace(".csv", f"_respaldo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
    shutil.copyfile(config.ARCHIVO_HISTORIAL, copia)
    with open(config.ARCHIVO_HISTORIAL, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=config.CAMPOS_HISTORIAL)
        escritor.writeheader()
        escritor.writerows(unicas)

    usuarios = len({f["NombreDeUsuario"].lower() for f in unicas})
    ciudades = len({f["Ciudad"] for f in unicas})
    print(f"\nListo: historial_global.csv tiene {len(unicas)} consultas de {usuarios} usuario(s) "
          f"en {ciudades} ciudad(es) ({len(todas) - len(unicas)} repetidas eliminadas).")
    print(f"Copia de seguridad del anterior: {os.path.basename(copia)}")
    print("Ahora podés generar el Excel con: python generar_excel_graficos.py")


def main():
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    if len(sys.argv) < 2:
        print(__doc__)
        return
    try:
        consolidar(sys.argv[1:])
    except (OSError, ValueError, csv.Error) as e:
        print(f"No se pudo consolidar: {e}")


if __name__ == "__main__":
    main()
