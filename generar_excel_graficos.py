"""
generar_excel_graficos.py - Genera el Excel con los gráficos sin abrir la app.

Hace lo mismo que la opción 3 del Menú Principal ("Generar el Excel con los 3
gráficos"): lee historial_global.csv y crea graficos_guardianclima.xlsx.
Útil después de consolidar en un solo CSV las consultas de todo el grupo.

Uso:
    python generar_excel_graficos.py                  # línea = ciudad más consultada
    python generar_excel_graficos.py "Buenos Aires"   # línea = ciudad elegida
"""

import sys

import excel_graficos
import historial


def main():
    ciudad = sys.argv[1] if len(sys.argv) > 1 else None
    try:
        ruta, ciudad_usada = excel_graficos.generar_excel(historial.leer_historial(), ciudad)
    except (RuntimeError, OSError) as e:
        print(f"No se pudo generar el Excel: {e}")
        return
    print(f"Listo: {ruta} (gráfico de líneas: {ciudad_usada})")
    excel_graficos.abrir_archivo(ruta)


if __name__ == "__main__":
    main()
