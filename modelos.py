"""
Backend/modelos.py
Chef-Costos | Universidad de La Sabana
Clases POO que encapsulan la lógica de negocio del restaurante.
"""


class Ingrediente:
    """Representa un ingrediente con su historial de precios."""

    def __init__(self, id_ingrediente: int, nombre: str,
                 unidad: str, id_categoria: int, id_proveedor: int):
        self.id_ingrediente = id_ingrediente
        self.nombre         = nombre
        self.unidad         = unidad
        self.id_categoria   = id_categoria
        self.id_proveedor   = id_proveedor

    def __str__(self):
        return f"Ingrediente({self.nombre}, {self.unidad})"


class RegistroCosto:
    """
    Encapsula un registro de la Tabla de Hechos Fact_Costos.
    Calcula inflación, costo total del plato y precio sugerido de venta.
    """

    MARGEN_VENTA   = 0.35   # +35% sobre el costo del plato
    UMBRAL_ALERTA  = 0.20   # >20% de inflación genera alerta

    def __init__(self, nombre_plato: str, precio_historico: float,
                 precio_mercado: float, cantidad_usada: float):
        if precio_historico <= 0:
            raise ValueError("El precio histórico debe ser mayor a cero.")
        if precio_mercado < 0:
            raise ValueError("El precio de mercado no puede ser negativo.")
        if cantidad_usada <= 0:
            raise ValueError("La cantidad usada debe ser mayor a cero.")

        self.nombre_plato      = nombre_plato.strip().title()
        self.precio_historico  = precio_historico
        self.precio_mercado    = precio_mercado
        self.cantidad_usada    = cantidad_usada

    @property
    def inflacion(self) -> float:
        """Calcula el porcentaje de inflación del ingrediente."""
        return ((self.precio_mercado - self.precio_historico)
                / self.precio_historico) * 100

    @property
    def tiene_alerta(self) -> bool:
        """Retorna True si la inflación supera el umbral definido."""
        return self.inflacion > (self.UMBRAL_ALERTA * 100)

    @property
    def costo_plato(self) -> float:
        """Costo real del ingrediente en el plato = precio_mercado × cantidad."""
        return self.precio_mercado * self.cantidad_usada

    @property
    def precio_sugerido(self) -> float:
        """Precio sugerido de venta = costo_plato × (1 + margen)."""
        return self.costo_plato * (1 + self.MARGEN_VENTA)

    def resumen(self) -> dict:
        return {
            "plato":             self.nombre_plato,
            "precio_historico":  self.precio_historico,
            "precio_mercado":    self.precio_mercado,
            "cantidad_usada":    self.cantidad_usada,
            "inflacion_pct":     round(self.inflacion, 2),
            "alerta":            self.tiene_alerta,
            "costo_plato":       round(self.costo_plato, 2),
            "precio_sugerido":   round(self.precio_sugerido, 2),
        }

    def __str__(self):
        alerta = " ALERTA INFLACIÓN" if self.tiene_alerta else " Normal"
        return (
            f"Plato: {self.nombre_plato}\n"
            f"  Precio histórico : ${self.precio_historico:,.0f}\n"
            f"  Precio mercado   : ${self.precio_mercado:,.0f}\n"
            f"  Inflación        : {self.inflacion:.1f}%  {alerta}\n"
            f"  Costo del plato  : ${self.costo_plato:,.0f}\n"
            f"  Precio sugerido  : ${self.precio_sugerido:,.0f}"
        )


class Restaurante:
    """
    Clase orquestadora del restaurante.
    Administra una colección de RegistroCosto y genera reportes.
    """

    def __init__(self, nombre: str):
        self.nombre   = nombre
        self._costos: list[RegistroCosto] = []

    def agregar_registro(self, registro: RegistroCosto):
        self._costos.append(registro)

    def registros_con_alerta(self) -> list[RegistroCosto]:
        return [r for r in self._costos if r.tiene_alerta]

    def inflacion_promedio(self) -> float:
        if not self._costos:
            return 0.0
        return sum(r.inflacion for r in self._costos) / len(self._costos)

    def ingrediente_mas_inflado(self) -> RegistroCosto | None:
        if not self._costos:
            return None
        return max(self._costos, key=lambda r: r.inflacion)

    def reporte_general(self) -> str:
        if not self._costos:
            return "Sin registros."
        lineas = [f"📊 REPORTE — {self.nombre}",
                  "=" * 45]
        for r in self._costos:
            lineas.append(str(r))
            lineas.append("-" * 45)
        lineas.append(f"Inflación promedio: {self.inflacion_promedio():.1f}%")
        alertas = self.registros_con_alerta()
        lineas.append(f"Ingredientes con alerta (>20%): {len(alertas)}")
        return "\n".join(lineas)


# ── Test rápido ───────────────────────────────────────────────────
if __name__ == "__main__":
    r = RegistroCosto("Pollo a la Plancha", 12000, 15000, 0.3)
    print(r)
    print(f"\nResumen dict: {r.resumen()}")

    restaurante = Restaurante("Chef-Costos Demo")
    restaurante.agregar_registro(r)
    restaurante.agregar_registro(RegistroCosto("Lomo al Vino", 35000, 44000, 0.25))
    print("\n" + restaurante.reporte_general())
