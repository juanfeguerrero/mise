# Mise 🔪

**Motor de fichas técnicas inteligentes para cocina profesional.**
Escala recetas de forma no lineal, convierte peso↔volumen por densidad de cada
ingrediente y calcula costos dinámicos en tiempo real.

> Construido por alguien que pasó por la cocina: nace del problema real de
> estandarizar, escalar y costear recetas a escala de producción.

---

## El problema

Escalar una receta de 8 a 800 porciones **no es multiplicar por 100**. La harina
sí escala proporcional, pero la sal, los leudantes y las especias no: a gran
escala, multiplicarlos a ciegas arruina el plato. Y casi todo el software de
costeo asume que una "taza" siempre pesa lo mismo —cuando una taza de harina
pesa ~125 g y una de agua ~236 g—, lo que descuadra cualquier costo basado en
recetas escritas en volumen.

Mise resuelve las tres cosas en un solo motor:

1. **Escalado no lineal** configurable por ingrediente.
2. **Conversión peso↔volumen** usando la densidad real de cada insumo.
3. **Costeo dinámico** con precios que se pueden actualizar (p. ej. desde SIPSA-DANE).

---

## Qué hace, en 30 segundos

```python
from mise import INGREDIENT_LIBRARY as LIB, Recipe

pan = Recipe("Pan", base_yield=8)
pan.add(LIB["harina_trigo"], 500, "g")
pan.add(LIB["agua"], 320, "ml")
pan.add(LIB["sal"], 10, "g")        # marcada como sublineal

grande = pan.scale(80)              # factor 10
# harina -> 5000 g (x10)   |   sal -> 70.8 g  (NO 100 g)

pan.cost_per_portion()             # costo por porción en COP
pan.suggested_price(0.30)          # precio para 30% de food cost
```

Salida completa del demo:

```
Escalada a 80 porciones (factor 10):
  ingrediente           lineal x10    real (motor)      dif.
  Harina de trigo         5,000.00        5,000.00      0.00
  Sal fina                  100.00           70.79    -29.21  <- sublineal
  Levadura seca              70.00           55.60    -14.40  <- sublineal
```

---

## Cómo correrlo

```bash
git clone <tu-repo>
cd mise
pip install -r requirements.txt      # solo pytest; el motor es stdlib puro
python examples/demo.py              # ver el motor en acción
pytest -q                            # 20 pruebas
```

---

## El modelo de escalado (el corazón técnico)

Cada cantidad se escala como `cantidad_nueva = cantidad_base · f^α`, donde
`f` es el factor de escala y `α` el exponente del ingrediente:

| Estrategia     | α     | Para qué |
|----------------|-------|----------|
| `PROPORTIONAL` | 1.0   | Default correcto: mantiene la concentración (harina, agua, grasas). |
| `SUBLINEAR`    | < 1.0 | Sazón potente (sal, ají, especias) y leudantes: al ampliar, crece menos. |
| `CUSTOM`       | libre | Exponente definido por el modelador. |

**Fundamento (citable en la tesis):**
- Ley de potencia de Stevens en percepción del sabor (S = k·c^n); el salado es
  expansivo (exponente ~1.3–1.5 en estimación de magnitud).
- Estequiometría de leudantes (2 NaHCO₃ → Na₂CO₃ + H₂O + CO₂): el exceso deja
  residuo de sabor metálico.
- *Baker's percentage* como sistema de formulación.
- Bases de densidad de referencia: FAO/INFOODS Density DB v2.0, USDA FNDDS.

**Honestidad intelectual:** los valores de α por clase de ingrediente son una
**hipótesis inicial, no un valor cerrado**. El modelo es simétrico en escala
logarítmica; el sazonado real puede ser asimétrico entre ampliar y reducir.
Validar esos exponentes con catas/mediciones ciegas en cocina **es la
contribución experimental de la tesis de Ingeniería.**

---

## Arquitectura

```
src/mise/
  units.py        # dimensiones y unidades canónicas (g, ml, each)
  conversion.py   # conversión, incl. peso<->volumen por densidad
  ingredients.py  # modelo de ingrediente + biblioteca + carga CSV
  scaling.py      # motor de escalado no lineal  <- núcleo
  costing.py      # costeo dinámico y food cost   <- cara Administración
  recipe.py       # modelos Recipe/RecipeIngredient que integran todo
data/             # dataset semilla (reemplazable por SIPSA-DANE)
tests/            # 20 pruebas
examples/         # demo ejecutable
```

---

## Hacia dónde va (roadmap)

- [ ] **Tesis Ingeniería:** validar experimentalmente los exponentes de escalado.
- [ ] **Tesis Administración:** módulo de varianza teórico-vs-real (AvT) + matriz
      de ingeniería de menú de Kasavana–Smith con precios SIPSA reales.
- [ ] Conector de precios SIPSA-DANE para costeo dinámico automático.
- [ ] API REST (FastAPI) + frontend (React).
- [ ] Importador de recetas (formato Cooklang).

---

## Licencia

MIT — ver [LICENSE](LICENSE).
