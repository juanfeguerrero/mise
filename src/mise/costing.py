"""
Costeo dinámico y métricas de food cost (la cara de Administración).

Costo de una línea de receta:
    1. La cantidad de la receta se convierte a la dimensión del precio
       (g, ml o each), usando densidad si hace falta cruzar peso<->volumen.
    2. costo = cantidad_convertida * precio_por_unidad_canonica / factor_rendimiento

   Se divide por el factor de rendimiento (merma) porque la receta especifica el
   peso NETO (comestible), pero se paga el peso BRUTO comprado.

Métricas administrativas:
    - food cost %       = costo / precio_venta
    - precio sugerido   = costo_por_porcion / food_cost_objetivo
    - margen contribución = precio_venta - costo

Estas alimentan, aguas arriba, la matriz de ingeniería de menú de Kasavana-Smith.
"""
from __future__ import annotations

from typing import Optional

from .conversion import convert
from .ingredients import Ingredient


def line_cost(ingredient: Ingredient, amount: float, unit: str) -> float:
    """Costo de usar `amount` `unit` de un ingrediente, ajustado por merma."""
    if ingredient.price == 0:
        return 0.0
    target_unit = ingredient.price_dimension  # 'g', 'ml' o 'each'
    qty_canonical = convert(amount, unit, target_unit, ingredient.density_g_per_ml)
    return qty_canonical * ingredient.price_per_canonical / ingredient.yield_factor


def food_cost_percentage(cost: float, sale_price: float) -> float:
    """Food cost como fracción del precio de venta (0.30 = 30%)."""
    if sale_price <= 0:
        raise ValueError("El precio de venta debe ser positivo.")
    return cost / sale_price


def suggested_price(cost_per_portion: float, target_food_cost: float = 0.30) -> float:
    """Precio de venta para alcanzar un food cost objetivo (p. ej. 0.30 = 30%)."""
    if not (0 < target_food_cost < 1):
        raise ValueError("El food cost objetivo debe estar en (0, 1).")
    return cost_per_portion / target_food_cost


def contribution_margin(sale_price: float, cost: float) -> float:
    """Margen de contribución absoluto por porción."""
    return sale_price - cost
