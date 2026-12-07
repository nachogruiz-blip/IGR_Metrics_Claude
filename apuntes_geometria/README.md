# Análisis funcional y geometría diferencial — apuntes

Apuntes de nivel de **cuarto curso de Matemáticas / máster** sobre análisis funcional y geometría
diferencial, con el hilo conductor de los **vectores contravariantes y covariantes**, y sus aplicaciones en
**física**, **estadística**, **procesos estocásticos** y **finanzas**.

- 📘 **PDF**: [`latex/main.pdf`](latex/main.pdf) (74 págs.): cada teorema con una explicación «En palabras», capítulo de notación y nomenclatura, y soluciones de los 40 ejercicios en el apéndice B
- 🐍 **Paquete `geodif/`**: cada resultado con contenido numérico implementado y verificado por tests.
- 📈 **Figuras**: `figuras/` (se regeneran con `python scripts/generar_figuras.py`).

## Contenido

| Parte | Capítulos |
|---|---|
| I. Análisis funcional | 1 Banach y operadores (Hahn–Banach, Baire, topologías débiles, Fenchel) · 2 Hilbert y teoría espectral (Riesz, compactos, Mercer, Karhunen–Loève, operadores no acotados) · 3 Distribuciones, Sobolev, semigrupos, Feynman–Kac · 4 Medidas gaussianas, Cameron–Martin, teorema fundamental de valoración, medidas de riesgo |
| II. Geometría diferencial | 5 Álgebra multilineal: co/contravarianza, tensores, métricas, álgebra exterior · 6 Variedades, fibrados, formas, Stokes · 7 Riemann: Levi-Civita, geodésicas, curvatura, Laplace–Beltrami · 8 Grupos de Lie, Noether |
| III. Física | 9 Mecánica lagrangiana/hamiltoniana, geometría simpléctica, integradores · 10 Relatividad, tensor de Faraday, Schwarzschild |
| IV. Estadística y estocástica | 11 Geometría de la información: Fisher, Cramér–Rao, familias exponenciales, gradiente natural · 12 Itô/Stratonovich, browniano en variedades, la difusión como métrica inversa, Varadhan |
| V. Finanzas | 13 Carteras covariantes (Markowitz), variedad de covarianzas, volatilidad implícita como distancia geodésica (BBF, SABR e hiperbólico) |

## Uso

```bash
cd apuntes_geometria
pip install -r requirements.txt
pytest tests                       # 40 tests, ~5 s, sin red
python scripts/generar_figuras.py
cd latex && latexmk -pdf main.tex
```

```python
import numpy as np
from geodif import riemann, finance
riemann.gaussian_curvature(riemann.sphere_metric(2.0), [0.9, 0.3])   # ≈ 0.25
finance.sabr_normal_vol_geodesic(1.0, [0.8, 1.2], alpha0=0.2, nu=0.6) # = Hagan β=ρ=0
```
