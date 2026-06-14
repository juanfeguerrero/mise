"""
Conversión de unidades, incluyendo el cruce peso <-> volumen por densidad.

Ejemplo del problema real: una taza de agua pesa ~236 g, pero una taza de
harina pesa ~125 g. Sin densidad por ingrediente, todo costeo basado en
recetas escritas en volumen (tazas, cucharadas) queda mal calculado.

Densidades de referencia: para producción seria, alimentar desde
FAO/INFOODS Density Database v2.0 y USDA FNDDS. Aquí se pasan por ingrediente.
"""
from __future__ import annotations

from typing import Optional

from .units import Dimension, dimension_of, to_canonical, from_canonical


def convert(
    amount: float,
    from_unit: str,
    to_unit: str,
    density_g_per_ml: Optional[float] = None,
) -> float:
    """
    Convierte `amount` de `from_unit` a `to_unit`.

    Si las unidades pertenecen a la misma dimensión, no se necesita densidad.
    Si se cruza MASA <-> VOLUMEN, `density_g_per_ml` es obligatoria.
    El cruce con CONTEO no está definido.
    """
    dim_from = dimension_of(from_unit)
    dim_to = dimension_of(to_unit)

    if dim_from == dim_to:
        return from_canonical(to_canonical(amount, from_unit), to_unit)

    if Dimension.COUNT in (dim_from, dim_to):
        raise ValueError(
            "No se puede convertir entre conteo y peso/volumen "
            "sin un peso por pieza."
        )

    if density_g_per_ml is None or density_g_per_ml <= 0:
        raise ValueError(
            "Se requiere una densidad (g/ml) positiva para convertir "
            "entre peso y volumen."
        )

    canonical = to_canonical(amount, from_unit)  # g si MASA, ml si VOLUMEN
    if dim_from == Dimension.MASS:           # g -> ml
        ml = canonical / density_g_per_ml
        return from_canonical(ml, to_unit)
    else:                                    # ml -> g
        grams = canonical * density_g_per_ml
        return from_canonical(grams, to_unit)


def to_grams(amount: float, unit: str, density_g_per_ml: Optional[float] = None) -> float:
    """Atajo: convierte cualquier cantidad a gramos."""
    return convert(amount, unit, "g", density_g_per_ml)


def to_milliliters(amount: float, unit: str, density_g_per_ml: Optional[float] = None) -> float:
    """Atajo: convierte cualquier cantidad a mililitros."""
    return convert(amount, unit, "ml", density_g_per_ml)
