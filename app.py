"""
Frontend/app.py
Chef-Costos | Universidad de La Sabana
Interfaz gráfica Tkinter con CRUD completo, botón Power BI y manejo de errores.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import subprocess
import os
import sys
from datetime import date

# Asegurar que Backend/ sea importable desde cualquier ubicación
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, "Backend"))

import database as db
from modelos import RegistroCosto

PBIX_PATH = os.path.join(ROOT_DIR, "PowerBI", "chef_costos.pbix")

# ── Paleta de colores ──────────────────────────────────────────────
C = {
    "bg":        "#1C1C2E",
    "panel":     "#2A2A40",
    "card":      "#32324E",
    "accent":    "#F0A500",
    "accent2":   "#E05C5C",
    "success":   "#4CAF7D",
    "text":      "#F0F0F0",
    "subtext":   "#AAAACC",
    "entry_bg":  "#3C3C58",
    "header_bg": "#F0A500",
    "header_fg": "#1C1C2E",
    "btn_crud":  "#F0A500",
    "btn_pbi":   "#217346",
    "btn_del":   "#E05C5C",
    "tbl_odd":   "#2A2A40",
    "tbl_even":  "#32324E",
}

COLUMNAS = (
    "ID", "Ingrediente", "Plato", "Precio Histórico",
    "Precio Mercado", "Cantidad", "Inflación %",
    "Precio Sugerido", "Fecha", "Categoría", "Proveedor"
)


class ChefCostosApp:

    def __init__(self, root: tk.Tk):
        self.root = root
        self._configurar_ventana()
        self._build_header()
        self._build_form()
        self._build_botones()
        self._build_tabla()
        self._build_statusbar()
        self.cargar_tabla()

    # ── Configuración ventana ──────────────────────────────────────

    def _configurar_ventana(self):
        self.root.title("☕ Chef-Costos | Control de Inflación de Ingredientes")
        self.root.geometry("1300x780")
        self.root.minsize(1100, 700)
        self.root.configure(bg=C["bg"])
        self.root.resizable(True, True)

        # Centrar ventana
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth()  - 1300) // 2
        y = (self.root.winfo_screenheight() - 780)  // 2
        self.root.geometry(f"1300x780+{x}+{y}")

    # ── Header ─────────────────────────────────────────────────────

    def _build_header(self):
        header = tk.Frame(self.root, bg=C["accent"], height=70)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="👨‍🍳  CHEF-COSTOS",
            font=("Helvetica", 22, "bold"),
            bg=C["accent"], fg=C["header_fg"]
        ).pack(side="left", padx=20, pady=10)

        tk.Label(
            header,
            text="Control de Costos e Inflación de Ingredientes · Universidad de La Sabana",
            font=("Helvetica", 10),
            bg=C["accent"], fg=C["header_fg"]
        ).pack(side="left", padx=5, pady=10)

        tk.Label(
            header,
            text=f"📅 {date.today().strftime('%d/%m/%Y')}",
            font=("Helvetica", 11, "bold"),
            bg=C["accent"], fg=C["header_fg"]
        ).pack(side="right", padx=20)

    # ── Formulario de entrada ──────────────────────────────────────

    def _build_form(self):
        form_frame = tk.LabelFrame(
            self.root, text="  📋 Registro de Ingrediente  ",
            bg=C["panel"], fg=C["accent"],
            font=("Helvetica", 10, "bold"),
            relief="flat", bd=2
        )
        form_frame.pack(fill="x", padx=15, pady=(10, 0))

        # Cargar ingredientes para el combobox
        self._ingredientes = db.obtener_ingredientes()
        ing_nombres = [f"{i[0]} - {i[1]} ({i[2]})" for i in self._ingredientes]

        campos = [
            ("Ingrediente:",      "combo",  ing_nombres),
            ("Nombre del Plato:", "entry",  None),
            ("Precio Histórico:", "entry",  None),
            ("Precio Mercado:",   "entry",  None),
            ("Cantidad Usada:",   "entry",  None),
            ("Fecha (YYYY-MM-DD):","entry", None),
        ]

        self.vars = {}
        for col, (label, tipo, opciones) in enumerate(campos):
            tk.Label(
                form_frame, text=label, bg=C["panel"],
                fg=C["subtext"], font=("Helvetica", 9)
            ).grid(row=0, column=col, padx=8, pady=(8, 2), sticky="w")

            if tipo == "combo":
                var = tk.StringVar()
                widget = ttk.Combobox(
                    form_frame, textvariable=var,
                    values=opciones, width=22, state="readonly"
                )
                widget.current(0)
            else:
                var = tk.StringVar()
                if label.startswith("Fecha"):
                    var.set(str(date.today()))
                widget = tk.Entry(
                    form_frame, textvariable=var,
                    bg=C["entry_bg"], fg=C["text"],
                    insertbackground=C["text"],
                    relief="flat", font=("Helvetica", 10), width=18
                )

            widget.grid(row=1, column=col, padx=8, pady=(0, 10), sticky="ew")
            self.vars[label] = var

        form_frame.columnconfigure(list(range(len(campos))), weight=1)

    # ── Botones CRUD + Power BI ────────────────────────────────────

    def _build_botones(self):
        btn_frame = tk.Frame(self.root, bg=C["bg"])
        btn_frame.pack(fill="x", padx=15, pady=6)

        botones = [
            ("➕  REGISTRAR",    self.registrar,    C["btn_crud"],  C["header_fg"]),
            ("📋  VER / LEER",   self.cargar_tabla, C["card"],      C["accent"]),
            ("✏️  ACTUALIZAR",   self.actualizar,   C["card"],      C["accent"]),
            ("🗑️  ELIMINAR",     self.eliminar,     C["btn_del"],   C["text"]),
            ("📊  ABRIR POWER BI", self.abrir_powerbi, C["btn_pbi"], "#FFFFFF"),
        ]

        for texto, cmd, bg, fg in botones:
            tk.Button(
                btn_frame, text=texto, command=cmd,
                bg=bg, fg=fg,
                font=("Helvetica", 10, "bold"),
                relief="flat", cursor="hand2",
                padx=18, pady=8,
                activebackground=C["accent"],
                activeforeground=C["header_fg"]
            ).pack(side="left", padx=6)

        # Indicador de alertas
        self.lbl_alerta = tk.Label(
            btn_frame, text="", bg=C["bg"],
            fg=C["accent2"], font=("Helvetica", 10, "bold")
        )
        self.lbl_alerta.pack(side="right", padx=12)

    # ── Tabla de resultados ────────────────────────────────────────

    def _build_tabla(self):
        tabla_frame = tk.Frame(self.root, bg=C["bg"])
        tabla_frame.pack(fill="both", expand=True, padx=15, pady=(0, 5))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Custom.Treeview",
            background=C["tbl_odd"],
            foreground=C["text"],
            rowheight=26,
            fieldbackground=C["tbl_odd"],
            borderwidth=0,
            font=("Helvetica", 9),
        )
        style.configure(
            "Custom.Treeview.Heading",
            background=C["card"],
            foreground=C["accent"],
            font=("Helvetica", 9, "bold"),
            relief="flat",
        )
        style.map("Custom.Treeview",
                  background=[("selected", C["accent"])],
                  foreground=[("selected", C["header_fg"])])

        self.tree = ttk.Treeview(
            tabla_frame,
            columns=COLUMNAS,
            show="headings",
            style="Custom.Treeview",
            selectmode="browse"
        )

        anchos = [50, 140, 150, 120, 120, 80, 90, 120, 95, 100, 130]
        for col, ancho in zip(COLUMNAS, anchos):
            self.tree.heading(col, text=col,
                              command=lambda c=col: self._ordenar(c))
            self.tree.column(col, width=ancho, anchor="center")

        self.tree.tag_configure("alerta",  background="#4A1C1C", foreground="#FF8080")
        self.tree.tag_configure("normal",  background=C["tbl_odd"])
        self.tree.tag_configure("par",     background=C["tbl_even"])

        # Scrollbars
        sb_y = ttk.Scrollbar(tabla_frame, orient="vertical",   command=self.tree.yview)
        sb_x = ttk.Scrollbar(tabla_frame, orient="horizontal",  command=self.tree.xview)
        self.tree.configure(yscroll=sb_y.set, xscroll=sb_x.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        sb_y.grid(row=0, column=1, sticky="ns")
        sb_x.grid(row=1, column=0, sticky="ew")

        tabla_frame.rowconfigure(0, weight=1)
        tabla_frame.columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self._seleccionar_fila)

    # ── Barra de estado ────────────────────────────────────────────

    def _build_statusbar(self):
        self.status_var = tk.StringVar(value="✅ Sistema listo.")
        tk.Label(
            self.root, textvariable=self.status_var,
            bg=C["panel"], fg=C["subtext"],
            font=("Helvetica", 9), anchor="w", padx=10
        ).pack(fill="x", side="bottom")

    def _set_status(self, msg: str):
        self.status_var.set(msg)

    # ── Ordenar columnas ───────────────────────────────────────────

    def _ordenar(self, col):
        datos = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        try:
            datos.sort(key=lambda t: float(t[0].replace("$", "").replace(",", "").replace("%", "")))
        except ValueError:
            datos.sort()
        for i, (_, k) in enumerate(datos):
            self.tree.move(k, "", i)

    # ── Seleccionar fila → rellenar formulario ─────────────────────

    def _seleccionar_fila(self, event=None):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0])["values"]
        # Mapear ingrediente al combo
        for i, ing in enumerate(self._ingredientes):
            if ing[1] == vals[1]:
                self.vars["Ingrediente:"].set(
                    f"{ing[0]} - {ing[1]} ({ing[2]})"
                )
                break
        self.vars["Nombre del Plato:"].set(vals[2])
        self.vars["Precio Histórico:"].set(vals[3])
        self.vars["Precio Mercado:"].set(vals[4])
        self.vars["Cantidad Usada:"].set(vals[5])
        self.vars["Fecha (YYYY-MM-DD):"].set(vals[8])
        self._id_seleccionado = vals[0]

    # ── CRUD ───────────────────────────────────────────────────────

    def _parsear_form(self):
        """Extrae y valida los campos del formulario. Retorna dict o lanza ValueError."""
        ing_str = self.vars["Ingrediente:"].get()
        if not ing_str:
            raise ValueError("Selecciona un ingrediente.")
        id_ingrediente = int(ing_str.split(" - ")[0])

        nombre_plato = self.vars["Nombre del Plato:"].get().strip()
        if not nombre_plato:
            raise ValueError("El nombre del plato no puede estar vacío.")

        try:
            precio_hist = float(self.vars["Precio Histórico:"].get())
            precio_mkt  = float(self.vars["Precio Mercado:"].get())
            cantidad    = float(self.vars["Cantidad Usada:"].get())
        except ValueError:
            raise ValueError("Precios y cantidad deben ser números válidos.")

        fecha = self.vars["Fecha (YYYY-MM-DD):"].get().strip()
        if len(fecha) != 10:
            raise ValueError("La fecha debe tener el formato YYYY-MM-DD.")

        # Validar con la clase POO
        rc = RegistroCosto(nombre_plato, precio_hist, precio_mkt, cantidad)

        return {
            "id_ingrediente":  id_ingrediente,
            "nombre_plato":    rc.nombre_plato,
            "precio_historico": rc.precio_historico,
            "precio_mercado":  rc.precio_mercado,
            "cantidad_usada":  rc.cantidad_usada,
            "fecha":           fecha,
            "objeto":          rc,
        }

    def registrar(self):
        try:
            datos = self._parsear_form()
            db.insertar_costo(
                datos["id_ingrediente"], datos["nombre_plato"],
                datos["precio_historico"], datos["precio_mercado"],
                datos["cantidad_usada"], datos["fecha"]
            )
            if datos["objeto"].tiene_alerta:
                messagebox.showwarning(
                    "⚠️ Alerta de Inflación",
                    f"El plato '{datos['nombre_plato']}' tiene una inflación de "
                    f"{datos['objeto'].inflacion:.1f}%, superior al 20%.\n\n"
                    f"Precio sugerido de venta: ${datos['objeto'].precio_sugerido:,.0f}"
                )
            else:
                messagebox.showinfo("✅ Éxito", "Registro guardado correctamente.")
            self.cargar_tabla()
            self._set_status(f"✅ Registro '{datos['nombre_plato']}' guardado.")
        except ValueError as e:
            messagebox.showerror("❌ Error de validación", str(e))
            self._set_status(f"❌ Error: {e}")
        except Exception as e:
            messagebox.showerror("❌ Error inesperado", str(e))

    def cargar_tabla(self):
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)

            filas = db.leer_costos()
            alertas = 0

            for i, fila in enumerate(filas):
                inflacion = fila[6]
                tag = "alerta" if inflacion > 20 else ("par" if i % 2 == 0 else "normal")
                if inflacion > 20:
                    alertas += 1

                valores = list(fila)
                valores[3] = f"${valores[3]:,.0f}"
                valores[4] = f"${valores[4]:,.0f}"
                valores[6] = f"{valores[6]:.1f}%"
                valores[7] = f"${valores[7]:,.0f}"

                self.tree.insert("", "end", values=valores, tags=(tag,))

            self._set_status(f"📋 {len(filas)} registros cargados.")
            if alertas > 0:
                self.lbl_alerta.config(
                    text=f"⚠️ {alertas} ingrediente(s) con inflación >20%"
                )
            else:
                self.lbl_alerta.config(text="✅ Sin alertas de inflación")
        except Exception as e:
            messagebox.showerror("❌ Error al cargar datos", str(e))

    def actualizar(self):
        try:
            if not hasattr(self, "_id_seleccionado"):
                messagebox.showwarning("⚠️ Atención",
                    "Selecciona un registro de la tabla para actualizar.")
                return
            datos = self._parsear_form()
            db.actualizar_costo(
                self._id_seleccionado,
                datos["precio_historico"], datos["precio_mercado"],
                datos["cantidad_usada"],   datos["nombre_plato"]
            )
            messagebox.showinfo("✅ Actualizado",
                f"Registro #{self._id_seleccionado} actualizado correctamente.")
            self.cargar_tabla()
            self._set_status(f"✏️ Registro #{self._id_seleccionado} actualizado.")
        except ValueError as e:
            messagebox.showerror("❌ Error de validación", str(e))
        except Exception as e:
            messagebox.showerror("❌ Error inesperado", str(e))

    def eliminar(self):
        try:
            if not hasattr(self, "_id_seleccionado"):
                messagebox.showwarning("⚠️ Atención",
                    "Selecciona un registro de la tabla para eliminar.")
                return
            confirmar = messagebox.askyesno(
                "🗑️ Confirmar eliminación",
                f"¿Estás seguro de eliminar el registro #{self._id_seleccionado}?\n"
                "Esta acción no se puede deshacer."
            )
            if confirmar:
                db.eliminar_costo(self._id_seleccionado)
                messagebox.showinfo("✅ Eliminado",
                    f"Registro #{self._id_seleccionado} eliminado.")
                del self._id_seleccionado
                self.cargar_tabla()
                self._set_status("🗑️ Registro eliminado.")
        except Exception as e:
            messagebox.showerror("❌ Error al eliminar", str(e))

    def abrir_powerbi(self):
        try:
            if not os.path.exists(PBIX_PATH):
                messagebox.showwarning(
                    "📊 Power BI",
                    f"No se encontró el archivo .pbix en:\n{PBIX_PATH}\n\n"
                    "Asegúrate de que el archivo 'chef_costos.pbix' esté "
                    "en la carpeta PowerBI/ del proyecto."
                )
                return
            subprocess.Popen([PBIX_PATH], shell=True)
            self._set_status("📊 Power BI abierto correctamente.")
            messagebox.showinfo("📊 Power BI",
                "Abriendo el dashboard de Power BI...")
        except Exception as e:
            messagebox.showerror("❌ Error al abrir Power BI", str(e))


# ── Punto de entrada ───────────────────────────────────────────────
def lanzar_app():
    db.inicializar_db()
    root = tk.Tk()
    app = ChefCostosApp(root)
    root.mainloop()


if __name__ == "__main__":
    lanzar_app()
