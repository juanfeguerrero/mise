"""
Mise — motor de fichas técnicas inteligentes para cocina profesional.

Núcleo: escalado no lineal de recetas + conversión peso<->volumen por densidad
+ costeo dinámico. Pensado como base de tesis (Ingeniería + Administración) y
proyecto de portafolio.
"""
from .units import Dimension, dimension_of, to_canonical, from_canonical
from .conversion import convert, to_grams, to_milliliters
from .ingredients import (
    Ingredient,
    ScalingStrategy,
    INGREDIENT_LIBRARY,
    load_ingredients_from_csv,
    DEFAULT_SUBLINEAR_EXPONENT,
)
from .scaling import scale_amount, scale_for_ingredient, alpha_for
from .costing import (
    line_cost,
    food_cost_percentage,
    suggested_price,
    contribution_margin,
)
from .recipe import Recipe, RecipeIngredient

__version__ = "0.1.0"

__all__ = [
    "Dimension", "dimension_of", "to_canonical", "from_canonical",
    "convert", "to_grams", "to_milliliters",
    "Ingredient", "ScalingStrategy", "INGREDIENT_LIBRARY",
    "load_ingredients_from_csv", "DEFAULT_SUBLINEAR_EXPONENT",
    "scale_amount", "scale_for_ingredient", "alpha_for",
    "line_cost", "food_cost_percentage", "suggested_price", "contribution_margin",
    "Recipe", "RecipeIngredient",
    "__version__",
]
