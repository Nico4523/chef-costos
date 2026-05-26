"""
exportar_csv.py
Chef-Costos | Universidad de La Sabana
Exporta todas las tablas de la BD SQLite a archivos CSV
para conectarlos directamente en Power BI Desktop.

Uso: python exportar_csv.py
"""

import sqlite3
import csv
import os

DB_PATH  = os.path.join(os.path.dirname(__file__), "Backend", "chef_costos.db")
CSV_DIR  = os.path.join(os.path.dirname(__file__), "PowerBI", "datos_csv")

TABLAS = [
    "Dim_Categoria",
    "Dim_Proveedor",
    "Dim_Ingrediente",
    "Fact_Costos",
]


def exportar():
    if not os.path.exists(DB_PATH):
        print("❌ No se encontró chef_costos.db")
        print("   Corre primero: python main.py")
        return

    os.makedirs(CSV_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()

    for tabla in TABLAS:
        cur.execute(f"SELECT * FROM {tabla}")
        filas      = cur.fetchall()
        encabezado = [d[0] for d in cur.description]
        ruta_csv   = os.path.join(CSV_DIR, f"{tabla}.csv")

        with open(ruta_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(encabezado)
            writer.writerows(filas)

        print(f"✅ {tabla}.csv  →  {len(filas)} filas exportadas")

    conn.close()
    print(f"\n📁 CSVs guardados en: {CSV_DIR}")
    print("➡️  Ahora abre Power BI y conecta esa carpeta.")


if __name__ == "__main__":
    exportar()
