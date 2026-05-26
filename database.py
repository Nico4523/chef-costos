"""
Backend/database.py
Chef-Costos | Universidad de La Sabana
Gestión de la base de datos SQLite con Esquema Estrella.
Tablas: Dim_Categoria, Dim_Proveedor, Dim_Ingrediente, Fact_Costos
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "chef_costos.db")


def conectar():
    """Retorna una conexión a la base de datos."""
    return sqlite3.connect(DB_PATH)


def inicializar_db():
    """Crea las tablas y puebla con datos iniciales si están vacías."""
    conn = conectar()
    cur = conn.cursor()

    # ── DIMENSIONES ────────────────────────────────────────────────
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS Dim_Categoria (
            id_categoria   INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre         TEXT    NOT NULL UNIQUE,
            descripcion    TEXT
        );

        CREATE TABLE IF NOT EXISTS Dim_Proveedor (
            id_proveedor   INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre         TEXT    NOT NULL,
            ciudad         TEXT    NOT NULL,
            contacto       TEXT
        );

        CREATE TABLE IF NOT EXISTS Dim_Ingrediente (
            id_ingrediente  INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre          TEXT    NOT NULL UNIQUE,
            unidad_medida   TEXT    NOT NULL,
            id_categoria    INTEGER NOT NULL,
            id_proveedor    INTEGER NOT NULL,
            FOREIGN KEY (id_categoria)  REFERENCES Dim_Categoria(id_categoria),
            FOREIGN KEY (id_proveedor)  REFERENCES Dim_Proveedor(id_proveedor)
        );

        CREATE TABLE IF NOT EXISTS Fact_Costos (
            id_registro     INTEGER PRIMARY KEY AUTOINCREMENT,
            id_ingrediente  INTEGER NOT NULL,
            nombre_plato    TEXT    NOT NULL,
            precio_historico REAL   NOT NULL,
            precio_mercado  REAL    NOT NULL,
            cantidad_usada  REAL    NOT NULL DEFAULT 1.0,
            fecha_registro  TEXT    NOT NULL DEFAULT (date('now')),
            FOREIGN KEY (id_ingrediente) REFERENCES Dim_Ingrediente(id_ingrediente)
        );
    """)
    conn.commit()

    # ── DATOS INICIALES (mínimo 5 por tabla) ───────────────────────
    cur.execute("SELECT COUNT(*) FROM Dim_Categoria")
    if cur.fetchone()[0] == 0:
        categorias = [
            ("Proteínas",    "Carnes, pollo, huevos y mariscos"),
            ("Lácteos",      "Leche, queso, crema y mantequilla"),
            ("Verduras",     "Vegetales frescos y procesados"),
            ("Granos",       "Arroz, pasta, harinas y legumbres"),
            ("Condimentos",  "Especias, salsas y aderezos"),
            ("Frutas",       "Frutas frescas y deshidratadas"),
        ]
        cur.executemany(
            "INSERT INTO Dim_Categoria (nombre, descripcion) VALUES (?,?)",
            categorias
        )

    cur.execute("SELECT COUNT(*) FROM Dim_Proveedor")
    if cur.fetchone()[0] == 0:
        proveedores = [
            ("Carnes La Sabana",   "Bogotá",      "310-111-2233"),
            ("Lácteos El Campo",   "Chía",        "315-444-5566"),
            ("Verduras Frescas",   "Funza",       "320-777-8899"),
            ("Granos del Valle",   "Cali",        "300-222-3344"),
            ("Especias del Mundo", "Medellín",    "305-555-6677"),
            ("Frutas Tropicales",  "Villeta",     "318-888-9900"),
        ]
        cur.executemany(
            "INSERT INTO Dim_Proveedor (nombre, ciudad, contacto) VALUES (?,?,?)",
            proveedores
        )

    cur.execute("SELECT COUNT(*) FROM Dim_Ingrediente")
    if cur.fetchone()[0] == 0:
        ingredientes = [
            ("Pechuga de Pollo", "kg",  1, 1),
            ("Queso Mozzarella", "kg",  2, 2),
            ("Tomate Cherry",    "kg",  3, 3),
            ("Arroz Blanco",     "kg",  4, 4),
            ("Orégano",          "gr", 5, 5),
            ("Lomo de Res",      "kg",  1, 1),
            ("Crema de Leche",   "lt",  2, 2),
            ("Espinaca",         "kg",  3, 3),
            ("Pasta Penne",      "kg",  4, 4),
            ("Limón",            "und", 6, 6),
        ]
        cur.executemany(
            "INSERT INTO Dim_Ingrediente (nombre, unidad_medida, id_categoria, id_proveedor) VALUES (?,?,?,?)",
            ingredientes
        )

    cur.execute("SELECT COUNT(*) FROM Fact_Costos")
    if cur.fetchone()[0] == 0:
        registros = [
            (1, "Pollo a la Plancha",    12000, 14500, 0.3, "2025-01-15"),
            (2, "Pizza Margarita",       18000, 22000, 0.25,"2025-02-10"),
            (3, "Ensalada Caprese",       8000,  9500, 0.2, "2025-03-05"),
            (4, "Arroz con Pollo",        5000,  5800, 0.5, "2025-04-20"),
            (5, "Pasta al Orégano",       3000,  3900, 5.0, "2025-05-12"),
            (6, "Lomo al Vino",          35000, 44000, 0.25,"2025-06-01"),
            (7, "Crema de Espinaca",      9000, 10200, 0.15,"2025-07-08"),
            (8, "Risotto de Espinaca",    7500,  8800, 0.3, "2025-08-14"),
            (9, "Pasta Penne al Pesto",  11000, 12500, 0.4, "2025-09-22"),
            (10,"Limonada Natural",       2500,  3200, 2.0, "2025-10-30"),
        ]
        cur.executemany(
            """INSERT INTO Fact_Costos
               (id_ingrediente, nombre_plato, precio_historico, precio_mercado,
                cantidad_usada, fecha_registro)
               VALUES (?,?,?,?,?,?)""",
            registros
        )

    conn.commit()
    conn.close()
    print(" Base de datos inicializada correctamente.")


# ── CRUD Fact_Costos ───────────────────────────────────────────────

def insertar_costo(id_ingrediente, nombre_plato, precio_historico,
                   precio_mercado, cantidad_usada, fecha):
    conn = conectar()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO Fact_Costos
            (id_ingrediente, nombre_plato, precio_historico,
             precio_mercado, cantidad_usada, fecha_registro)
        VALUES (?,?,?,?,?,?)
    """, (id_ingrediente, nombre_plato, precio_historico,
          precio_mercado, cantidad_usada, fecha))
    conn.commit()
    conn.close()


def leer_costos():
    conn = conectar()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            f.id_registro,
            i.nombre          AS Ingrediente,
            f.nombre_plato    AS Plato,
            f.precio_historico,
            f.precio_mercado,
            f.cantidad_usada,
            ROUND((f.precio_mercado - f.precio_historico)*100.0
                  / f.precio_historico, 2) AS inflacion_pct,
            ROUND(f.precio_mercado * f.cantidad_usada * 1.35, 2) AS precio_sugerido,
            f.fecha_registro,
            c.nombre          AS Categoria,
            p.nombre          AS Proveedor
        FROM Fact_Costos f
        JOIN Dim_Ingrediente i ON f.id_ingrediente = i.id_ingrediente
        JOIN Dim_Categoria   c ON i.id_categoria   = c.id_categoria
        JOIN Dim_Proveedor   p ON i.id_proveedor   = p.id_proveedor
        ORDER BY f.id_registro DESC
    """)
    filas = cur.fetchall()
    conn.close()
    return filas


def actualizar_costo(id_registro, precio_historico, precio_mercado,
                     cantidad_usada, nombre_plato):
    conn = conectar()
    cur = conn.cursor()
    cur.execute("""
        UPDATE Fact_Costos
        SET precio_historico = ?,
            precio_mercado   = ?,
            cantidad_usada   = ?,
            nombre_plato     = ?
        WHERE id_registro = ?
    """, (precio_historico, precio_mercado, cantidad_usada,
          nombre_plato, id_registro))
    conn.commit()
    conn.close()


def eliminar_costo(id_registro):
    conn = conectar()
    cur = conn.cursor()
    cur.execute("DELETE FROM Fact_Costos WHERE id_registro = ?", (id_registro,))
    conn.commit()
    conn.close()


def obtener_ingredientes():
    conn = conectar()
    cur = conn.cursor()
    cur.execute("SELECT id_ingrediente, nombre, unidad_medida FROM Dim_Ingrediente ORDER BY nombre")
    rows = cur.fetchall()
    conn.close()
    return rows


if __name__ == "__main__":
    inicializar_db()
