"""
Demo de Mise: escala una receta de pan, convierte peso<->volumen por densidad
y costea en COP. Ejecutar:  python examples/demo.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from mise import INGREDIENT_LIBRARY as LIB, Recipe, to_grams, to_milliliters

COP = lambda x: f"${x:,.0f}"


def fmt(amount: float) -> str:
    return f"{amount:,.2f}"


def main() -> None:
    # --- Receta base: pan sencillo para 8 porciones ---
    pan = Recipe("Pan sencillo", base_yield=8)
    pan.add(LIB["harina_trigo"], 500, "g")
    pan.add(LIB["agua"], 320, "ml")
    pan.add(LIB["sal"], 10, "g")          # sublineal (sazón)
    pan.add(LIB["levadura"], 7, "g")      # sublineal (leudante)
    pan.add(LIB["aceite"], 20, "ml")

    print("=" * 60)
    print("  MISE — demo del motor")
    print("=" * 60)

    print(f"\nReceta base: {pan.name} ({pan.base_yield} porciones)")
    for it in pan.items:
        strat = it.ingredient.scaling_strategy.value
        print(f"  - {it.ingredient.name:<18} {fmt(it.amount):>8} {it.unit:<4} "
              f"[{strat}, alpha={it.ingredient.alpha}]")

    # --- Escalar de 8 a 80 porciones (factor 10) ---
    grande = pan.scale(80)
    print(f"\nEscalada a {grande.base_yield} porciones (factor 10):")
    print(f"  {'ingrediente':<18}{'lineal x10':>14}{'real (motor)':>16}{'dif.':>10}")
    for base_it, new_it in zip(pan.items, grande.items):
        lineal = base_it.amount * 10
        dif = new_it.amount - lineal
        flag = "  <- sublineal" if abs(dif) > 1e-6 else ""
        print(f"  {new_it.ingredient.name:<18}{fmt(lineal):>14}{fmt(new_it.amount):>16}"
              f"{fmt(dif):>10}{flag}")

    print("\n  Nota: la sal NO se multiplica x10. Con alpha=0.85, 10^0.85 ≈ "
          f"{10**0.85:.2f}, así que pasa de 10 g a {fmt(grande.items[2].amount)} g")
    print("  en vez de 100 g. Eso evita un pan incomible a gran escala.")

    # --- Conversión peso <-> volumen por densidad ---
    print("\n" + "-" * 60)
    print("  Conversión peso <-> volumen por densidad")
    print("-" * 60)
    harina = LIB["harina_trigo"]
    agua = LIB["agua"]
    g_harina = to_grams(2, "cup", harina.density_g_per_ml)
    g_agua = to_grams(2, "cup", agua.density_g_per_ml)
    print(f"  2 tazas de harina (densidad {harina.density_g_per_ml}) = {fmt(g_harina)} g")
    print(f"  2 tazas de agua   (densidad {agua.density_g_per_ml}) = {fmt(g_agua)} g")
    print(f"  -> misma medida en volumen, {fmt(g_agua - g_harina)} g de diferencia en peso.")

    # --- Costeo dinámico ---
    print("\n" + "-" * 60)
    print("  Costeo (precios COP de muestra)")
    print("-" * 60)
    for it in pan.items:
        print(f"  {it.ingredient.name:<18} {COP(it.cost()):>12}")
    print(f"  {'TOTAL receta':<18} {COP(pan.total_cost()):>12}")
    print(f"  {'Costo por porción':<18} {COP(pan.cost_per_portion()):>12}")

    target = 0.30
    precio = pan.suggested_price(target_food_cost=target)
    print(f"\n  Precio sugerido (food cost objetivo {int(target*100)}%): {COP(precio)}")
    print(f"  Food cost si se vende a {COP(8000)}: "
          f"{pan.food_cost_at(8000)*100:.1f}%")


if __name__ == "__main__":
    main()
