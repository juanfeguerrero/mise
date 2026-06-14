"""
Modelo de ingrediente.

Cada ingrediente lleva el conocimiento del chef codificado como datos:
    - densidad (g/ml)        -> permite cruzar peso <-> volumen
    - factor de rendimiento  -> porción comestible (merma); se compra bruto, se usa neto
    - precio + unidad        -> base del costeo dinámico
    - estrategia de escalado -> cómo se comporta al multiplicar la receta

Estrategias de escalado (el núcleo "no lineal" del proyecto):
    PROPORTIONAL : alpha = 1.0. Default matemáticamente correcto: mantiene la
                   concentración (p. ej. la sal al % del peso de harina, baker's %).
    SUBLINEAR    : alpha < 1.0. Heurística conservadora para ingredientes potentes
                   de "sazonar al gusto" (sal, ají, especias fuertes, ajo): al
                   ampliar el lote no se multiplica linealmente, se dosifica menos
                   y se ajusta. Motivada por la ley de potencia de Stevens (la
                   percepción del salado es expansiva). El exponente es un
                   PARÁMETRO A VALIDAR experimentalmente en cocina -> es la
                   contribución de la tesis, no un valor cerrado.
    CUSTOM       : alpha definido por quien modela.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Optional

from .units import to_canonical, dimension_of


class ScalingStrategy(str, Enum):
    PROPORTIONAL = "proportional"
    SUBLINEAR = "sublinear"
    CUSTOM = "custom"


# Exponente por defecto para la estrategia SUBLINEAR (hipótesis inicial; validar).
DEFAULT_SUBLINEAR_EXPONENT = 0.85


@dataclass
class Ingredient:
    name: str
    category: str = "general"
    density_g_per_ml: Optional[float] = None
    yield_factor: float = 1.0          # 0 < y <= 1 (porción comestible)
    price: float = 0.0                 # precio en moneda local por `price_unit`
    price_unit: str = "kg"             # unidad de compra (kg, l, each, ...)
    scaling_strategy: ScalingStrategy = ScalingStrategy.PROPORTIONAL
    scaling_exponent: float = 1.0      # solo usado por CUSTOM (o como override)

    def __post_init__(self) -> None:
        if not (0 < self.yield_factor <= 1):
            raise ValueError(
                f"yield_factor de {self.name!r} debe estar en (0, 1], "
                f"recibido {self.yield_factor}"
            )

    @property
    def alpha(self) -> float:
        """Exponente de escalado efectivo según la estrategia."""
        if self.scaling_strategy is ScalingStrategy.PROPORTIONAL:
            return 1.0
        if self.scaling_strategy is ScalingStrategy.SUBLINEAR:
            # Si el usuario dejó el exponente en 1.0, usa el default sublineal.
            return self.scaling_exponent if self.scaling_exponent != 1.0 else DEFAULT_SUBLINEAR_EXPONENT
        return self.scaling_exponent  # CUSTOM

    @property
    def price_per_canonical(self) -> float:
        """Precio por unidad canónica del precio (por g, por ml o por each)."""
        if self.price == 0:
            return 0.0
        return self.price / to_canonical(1.0, self.price_unit)

    @property
    def price_dimension(self) -> str:
        from .units import CANONICAL
        return CANONICAL[dimension_of(self.price_unit)]


# --- Biblioteca de muestra (precios aproximados en COP; densidades de referencia) ---
# Para producción: reemplazar por carga desde CSV / API SIPSA-DANE.
INGREDIENT_LIBRARY: Dict[str, Ingredient] = {
    "harina_trigo": Ingredient(
        "Harina de trigo", "secos", density_g_per_ml=0.53, yield_factor=1.0,
        price=3500, price_unit="kg", scaling_strategy=ScalingStrategy.PROPORTIONAL,
    ),
    "agua": Ingredient(
        "Agua", "liquidos", density_g_per_ml=1.0, yield_factor=1.0,
        price=0, price_unit="l", scaling_strategy=ScalingStrategy.PROPORTIONAL,
    ),
    "sal": Ingredient(
        "Sal fina", "sazon", density_g_per_ml=1.20, yield_factor=1.0,
        price=1800, price_unit="kg", scaling_strategy=ScalingStrategy.SUBLINEAR,
        scaling_exponent=0.85,
    ),
    "levadura": Ingredient(
        "Levadura seca", "leudantes", density_g_per_ml=0.70, yield_factor=1.0,
        price=28000, price_unit="kg", scaling_strategy=ScalingStrategy.SUBLINEAR,
        scaling_exponent=0.90,
    ),
    "aceite": Ingredient(
        "Aceite vegetal", "grasas", density_g_per_ml=0.92, yield_factor=1.0,
        price=12000, price_unit="l", scaling_strategy=ScalingStrategy.PROPORTIONAL,
    ),
    "azucar": Ingredient(
        "Azúcar", "secos", density_g_per_ml=0.85, yield_factor=1.0,
        price=4000, price_unit="kg", scaling_strategy=ScalingStrategy.PROPORTIONAL,
    ),
    "huevo": Ingredient(
        "Huevo", "proteina", density_g_per_ml=None, yield_factor=1.0,
        price=600, price_unit="each", scaling_strategy=ScalingStrategy.PROPORTIONAL,
    ),
    "queso_costeno": Ingredient(
        "Queso costeño", "lacteos", density_g_per_ml=None, yield_factor=0.95,
        price=18000, price_unit="kg", scaling_strategy=ScalingStrategy.PROPORTIONAL,
    ),
}


def load_ingredients_from_csv(path: str) -> Dict[str, Ingredient]:
    """
    Carga ingredientes desde un CSV con columnas:
    key,name,category,density_g_per_ml,yield_factor,price,price_unit,scaling_strategy,scaling_exponent
    Campos vacíos usan los valores por defecto del modelo.
    """
    out: Dict[str, Ingredient] = {}
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            density = row.get("density_g_per_ml") or ""
            out[row["key"]] = Ingredient(
                name=row["name"],
                category=row.get("category") or "general",
                density_g_per_ml=float(density) if density.strip() else None,
                yield_factor=float(row.get("yield_factor") or 1.0),
                price=float(row.get("price") or 0.0),
                price_unit=row.get("price_unit") or "kg",
                scaling_strategy=ScalingStrategy(row.get("scaling_strategy") or "proportional"),
                scaling_exponent=float(row.get("scaling_exponent") or 1.0),
            )
    return out
