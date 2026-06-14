"""
Motor de escalado de recetas.

Dado un factor f = rendimiento_objetivo / rendimiento_base, cada cantidad se
escala como:

        cantidad_nueva = cantidad_base * f ** alpha

donde alpha es el exponente de escalado del ingrediente:

    alpha = 1.0  -> escalado proporcional clásico (cantidad_nueva = cantidad_base * f)
    alpha < 1.0  -> escalado sublineal (al ampliar, crece MENOS que proporcional)

Por qué f ** alpha:
    Si la intensidad percibida sigue Stevens (P = k * c^n) y la concentración es
    c = masa_ingrediente / masa_total, escalar el ingrediente como f^alpha hace que
    la concentración varíe como f^(alpha-1). Con alpha = 1 la concentración (y por
    tanto el sabor) se mantiene constante: es el default correcto. Con alpha < 1,
    al ampliar el lote la concentración baja levemente, capturando la práctica de
    "no multiplicar la sal a ciegas, dosificar menos y ajustar".

LIMITACIÓN HONESTA (y pregunta de investigación para la tesis):
    El modelo es simétrico en escala logarítmica, así que aplica la misma
    corrección al ampliar y al reducir. El comportamiento real del sazonado puede
    ser asimétrico entre ampliar y reducir; los valores de alpha por clase de
    ingrediente deben validarse experimentalmente con catas/mediciones ciegas.
"""
from __future__ import annotations

from .ingredients import Ingredient, ScalingStrategy, DEFAULT_SUBLINEAR_EXPONENT


def alpha_for(strategy: ScalingStrategy, exponent: float = 1.0) -> float:
    """Exponente de escalado efectivo a partir de una estrategia + exponente."""
    if strategy is ScalingStrategy.PROPORTIONAL:
        return 1.0
    if strategy is ScalingStrategy.SUBLINEAR:
        return exponent if exponent != 1.0 else DEFAULT_SUBLINEAR_EXPONENT
    return exponent  # CUSTOM


def scale_amount(
    base_amount: float,
    factor: float,
    strategy: ScalingStrategy = ScalingStrategy.PROPORTIONAL,
    exponent: float = 1.0,
) -> float:
    """Escala una cantidad por `factor` aplicando la estrategia indicada."""
    if factor <= 0:
        raise ValueError("El factor de escala debe ser positivo.")
    return base_amount * (factor ** alpha_for(strategy, exponent))


def scale_for_ingredient(base_amount: float, factor: float, ingredient: Ingredient) -> float:
    """Escala una cantidad usando la estrategia/exponente propios del ingrediente."""
    return base_amount * (factor ** ingredient.alpha)
