"""
Primitivas de unidades.

Toda cantidad se reduce a una unidad canónica según su dimensión:
    - MASA    -> gramos (g)
    - VOLUMEN -> mililitros (ml)
    - CONTEO  -> unidad (each)

Cruzar entre MASA y VOLUMEN requiere la densidad del ingrediente (g/ml),
que es justo el problema que casi ningún software de costeo resuelve bien.
Los factores de conversión son constantes físicas estándar.
"""
from __future__ import annotations

from enum import Enum


class Dimension(str, Enum):
    MASS = "mass"
    VOLUME = "volume"
    COUNT = "count"


# Factores hacia la unidad canónica de cada dimensión.
MASS_TO_G = {
    "mg": 0.001,
    "g": 1.0,
    "kg": 1000.0,
    "oz": 28.349523125,
    "lb": 453.59237,
}

VOLUME_TO_ML = {
    "ml": 1.0,
    "l": 1000.0,
    "tsp": 4.92892159375,      # cucharadita
    "tbsp": 14.78676478125,    # cucharada
    "cup": 236.5882365,        # taza (US legal)
    "fl_oz": 29.5735295625,
}

COUNT_UNITS = {
    "each": 1.0,
    "unit": 1.0,
    "u": 1.0,
}

# Unidad canónica por dimensión.
CANONICAL = {
    Dimension.MASS: "g",
    Dimension.VOLUME: "ml",
    Dimension.COUNT: "each",
}

_UNIT_TABLE = {
    Dimension.MASS: MASS_TO_G,
    Dimension.VOLUME: VOLUME_TO_ML,
    Dimension.COUNT: COUNT_UNITS,
}


def dimension_of(unit: str) -> Dimension:
    """Devuelve la dimensión (MASA/VOLUMEN/CONTEO) a la que pertenece una unidad."""
    u = unit.strip().lower()
    for dim, table in _UNIT_TABLE.items():
        if u in table:
            return dim
    raise ValueError(f"Unidad desconocida: {unit!r}")


def to_canonical(amount: float, unit: str) -> float:
    """Convierte una cantidad a la unidad canónica de su dimensión (g, ml o each)."""
    dim = dimension_of(unit)
    return amount * _UNIT_TABLE[dim][unit.strip().lower()]


def from_canonical(value: float, unit: str) -> float:
    """Convierte un valor canónico (g, ml o each) hacia la unidad pedida."""
    dim = dimension_of(unit)
    return value / _UNIT_TABLE[dim][unit.strip().lower()]
