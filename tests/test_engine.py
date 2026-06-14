"""
Pruebas del motor de Mise.  Ejecutar:  pytest -q
"""
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from mise import (
    convert, to_grams, to_milliliters,
    Ingredient, ScalingStrategy, scale_amount,
    line_cost, suggested_price, food_cost_percentage,
    Recipe,
)


# ---------------------- Conversión de unidades ----------------------

def test_same_dimension_mass():
    assert math.isclose(convert(1, "kg", "g"), 1000.0)
    assert math.isclose(convert(500, "g", "kg"), 0.5)

def test_same_dimension_volume():
    assert math.isclose(convert(1, "l", "ml"), 1000.0)
    assert math.isclose(convert(1, "cup", "ml"), 236.5882365, rel_tol=1e-9)

def test_water_cup_to_grams():
    # Agua: densidad 1.0 -> 1 taza ~ 236.59 g
    assert math.isclose(to_grams(1, "cup", 1.0), 236.5882365, rel_tol=1e-9)

def test_flour_volume_vs_water_volume():
    # Misma medida en volumen, distinto peso por densidad.
    g_flour = to_grams(1, "cup", 0.53)
    g_water = to_grams(1, "cup", 1.0)
    assert g_water > g_flour
    assert math.isclose(g_flour, 236.5882365 * 0.53, rel_tol=1e-9)

def test_mass_to_volume_roundtrip():
    ml = to_milliliters(125, "g", 0.53)
    g = to_grams(ml, "ml", 0.53)
    assert math.isclose(g, 125.0, rel_tol=1e-9)

def test_cross_dimension_requires_density():
    with pytest.raises(ValueError):
        convert(1, "g", "ml")  # sin densidad

def test_count_cross_dimension_fails():
    with pytest.raises(ValueError):
        convert(1, "each", "g", density_g_per_ml=1.0)

def test_unknown_unit():
    with pytest.raises(ValueError):
        convert(1, "puñado", "g")


# ---------------------- Escalado ----------------------

def test_proportional_doubles():
    assert math.isclose(scale_amount(100, 2, ScalingStrategy.PROPORTIONAL), 200.0)

def test_factor_one_is_identity():
    assert math.isclose(scale_amount(37, 1, ScalingStrategy.SUBLINEAR, 0.85), 37.0)

def test_sublinear_grows_less_than_linear_when_scaling_up():
    linear = 10 * 10                 # factor 10, lineal
    sub = scale_amount(10, 10, ScalingStrategy.SUBLINEAR, 0.85)
    assert sub < linear
    assert math.isclose(sub, 10 * (10 ** 0.85), rel_tol=1e-9)

def test_sublinear_default_exponent_applies():
    # Exponente 1.0 en estrategia SUBLINEAR -> usa el default (0.85)
    ing = Ingredient("Sal", scaling_strategy=ScalingStrategy.SUBLINEAR)
    assert math.isclose(ing.alpha, 0.85)

def test_invalid_factor():
    with pytest.raises(ValueError):
        scale_amount(10, 0, ScalingStrategy.PROPORTIONAL)


# ---------------------- Costeo ----------------------

def test_line_cost_simple_mass():
    # 500 g de harina a 3500 COP/kg = 1750 COP
    harina = Ingredient("Harina", density_g_per_ml=0.53, price=3500, price_unit="kg")
    assert math.isclose(line_cost(harina, 500, "g"), 1750.0, rel_tol=1e-9)

def test_line_cost_with_yield_factor():
    # merma: yield 0.5 duplica el costo efectivo (se compra el doble)
    q = Ingredient("Queso", price=18000, price_unit="kg", yield_factor=0.5)
    assert math.isclose(line_cost(q, 1000, "g"), 36000.0, rel_tol=1e-9)

def test_line_cost_volume_priced_by_mass_uses_density():
    # receta en ml, precio por kg -> usa densidad para convertir
    aceite = Ingredient("Aceite", density_g_per_ml=0.92, price=10000, price_unit="kg")
    # 1000 ml * 0.92 g/ml = 920 g = 0.92 kg -> 9200 COP
    assert math.isclose(line_cost(aceite, 1000, "ml"), 9200.0, rel_tol=1e-9)

def test_count_priced_ingredient():
    huevo = Ingredient("Huevo", price=600, price_unit="each")
    assert math.isclose(line_cost(huevo, 12, "each"), 7200.0, rel_tol=1e-9)

def test_suggested_price_and_food_cost_inverse():
    price = suggested_price(3000, target_food_cost=0.30)
    assert math.isclose(price, 10000.0, rel_tol=1e-9)
    assert math.isclose(food_cost_percentage(3000, price), 0.30, rel_tol=1e-9)


# ---------------------- Receta (integración) ----------------------

def _bread():
    harina = Ingredient("Harina", density_g_per_ml=0.53, price=3500, price_unit="kg")
    agua = Ingredient("Agua", density_g_per_ml=1.0, price=0, price_unit="l")
    sal = Ingredient("Sal", density_g_per_ml=1.2, price=1800, price_unit="kg",
                     scaling_strategy=ScalingStrategy.SUBLINEAR, scaling_exponent=0.85)
    r = Recipe("Pan", base_yield=8)
    r.add(harina, 500, "g").add(agua, 320, "ml").add(sal, 10, "g")
    return r

def test_recipe_scaling_mixes_strategies():
    r = _bread()
    big = r.scale(80)  # factor 10
    # harina proporcional -> x10
    assert math.isclose(big.items[0].amount, 5000.0, rel_tol=1e-9)
    # sal sublineal -> 10 * 10^0.85, claramente < 100
    assert big.items[2].amount < 100
    assert math.isclose(big.items[2].amount, 10 * (10 ** 0.85), rel_tol=1e-9)

def test_recipe_cost_per_portion():
    r = _bread()
    # harina 1750 + agua 0 + sal: 10 g a 1800/kg = 18 COP -> total 1768; /8 porciones
    assert math.isclose(r.total_cost(), 1768.0, rel_tol=1e-9)
    assert math.isclose(r.cost_per_portion(), 221.0, rel_tol=1e-9)
