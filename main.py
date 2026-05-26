"""
main.py  ←  ORQUESTADOR PRINCIPAL
Chef-Costos | Universidad de La Sabana
Punto de entrada único que inicializa la BD y lanza la interfaz gráfica.

Uso:
    python main.py
"""

import sys
import os

# ── Rutas del proyecto ─────────────────────────────────────────────
ROOT_DIR     = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR  = os.path.join(ROOT_DIR, "Backend")
FRONTEND_DIR = os.path.join(ROOT_DIR, "Frontend")

sys.path.insert(0, BACKEND_DIR)
sys.path.insert(0, FRONTEND_DIR)


def main():
    print("=" * 55)
    print("     CHEF-COSTOS — Ecosistema Tecnológico End-to-End")
    print("   Universidad de La Sabana · Programación y Decisiones")
    print("=" * 55)

    # 1. Inicializar base de datos
    print("\n[1/2] Inicializando base de datos SQLite...")
    try:
        import database as db
        db.inicializar_db()
        print("       Base de datos lista.")
    except Exception as e:
        print(f"       Error en BD: {e}")
        sys.exit(1)

    # 2. Lanzar interfaz gráfica
    print("[2/2] Lanzando interfaz gráfica Tkinter...")
    try:
        from app import lanzar_app
        lanzar_app()
    except Exception as e:
        print(f"       Error en interfaz: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
