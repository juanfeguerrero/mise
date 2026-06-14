"""
Modelos de receta: unen escalado y costeo.

Una Receta tiene un rendimiento base (porciones) y una lista de líneas.
- scale(objetivo) devuelve una NUEVA receta con cada cantidad escalada según la
  estrategia de su ingrediente (la sal sublineal, la harina proporcional, etc.).
- total_cost() / cost_per_portion() aplican el costeo dinámico.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from .ingredients import Ingredient
from .scaling import scale_for_ingredient
from .costing import line_cost, suggested_price, food_cost_percentage


@dataclass
class RecipeIngredient:
    ingredient: Ingredient
    amount: float
    unit: str

    def cost(self) -> float:
        return line_cost(self.ingredient, self.amount, self.unit)


@dataclass
class Recipe:
    name: str
    base_yield: int                       # porciones que rinde la receta base
    items: List[RecipeIngredient] = field(default_factory=list)

    def add(self, ingredient: Ingredient, amount: float, unit: str) -> "Recipe":
        self.items.append(RecipeIngredient(ingredient, amount, unit))
        return self

    def scale(self, target_yield: int) -> "Recipe":
        """Devuelve una nueva receta escalada al rendimiento objetivo."""
        if target_yield <= 0:
            raise ValueError("El rendimiento objetivo debe ser positivo.")
        factor = target_yield / self.base_yield
        scaled_items = [
            RecipeIngredient(
                ingredient=it.ingredient,
                amount=scale_for_ingredient(it.amount, factor, it.ingredient),
                unit=it.unit,
            )
            for it in self.items
        ]
        return Recipe(name=f"{self.name} (x{target_yield})",
                      base_yield=target_yield, items=scaled_items)

    def total_cost(self) -> float:
        return sum(it.cost() for it in self.items)

    def cost_per_portion(self) -> float:
        return self.total_cost() / self.base_yield

    def suggested_price(self, target_food_cost: float = 0.30) -> float:
        return suggested_price(self.cost_per_portion(), target_food_cost)

    def food_cost_at(self, sale_price: float) -> float:
        return food_cost_percentage(self.cost_per_portion(), sale_price)
