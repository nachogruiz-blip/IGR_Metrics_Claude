# AGENTS.md — apuntes de análisis funcional y geometría diferencial

Guía para agentes de IA (y personas) que modifiquen `apuntes_geometria/`. Proyecto **independiente** del
resto del repo: dependencias propias (`requirements.txt`), tests propios. Documentación en **español**;
identificadores en inglés. `CLAUDE.md` es un enlace a este archivo.

## Estado (actualiza esta sección al terminar cada tarea)

- **Hecho (v0.1, dic. 2026)**: PDF de 52 págs. (`latex/main.pdf`): introducción + 13 capítulos en 5 partes
  (análisis funcional; geometría diferencial; física; estadística y procesos estocásticos; finanzas) +
  formulario + bibliografía comentada. Paquete `geodif/` con 7 módulos; 6 figuras; 33 tests (~5 s, sin red).
- **Hecho (v0.2, dic. 2026)**: apéndice B con las soluciones de los 40 ejercicios (`capitulos/B_soluciones.tex`,
  citadas como «sol. B.N.k»); funciones nuevas `functional.ou_kl_eigen`, `cvar_rockafellar_uryasev`, `cvar_dual`,
  `physics.leapfrog`, `polar_boost_rotation`; `tests/test_soluciones.py`. PDF de 58 págs.; 40 tests.
- **Hecho (v0.3, dic. 2026)**: recuadro «En palabras» (entorno `explicacion`) tras cada uno de los 51 teoremas y
  proposiciones (qué dice, papel de las hipótesis con contraejemplos, ejemplo, para qué sirve) y capítulo
  `00b_notacion.tex` «Notación y nomenclatura» (cómo leer índices, ~200 símbolos por áreas con la sección donde
  aparecen, homonimias y abreviaturas).
- **Hecho (v0.4, dic. 2026)**: nomenclatura autoexplicativa: cada símbolo con lectura en voz alta, tipo de objeto
  (vector, covector, tensor (r,s), espacio, operador…), definición autocontenida con fórmula y ejemplo mínimo, y
  sección donde aparece; vocabulario básico previo (norma, completo, compacto, martingala…). PDF de 81 págs.
- **Pendiente / ideas**: término de orden T de Hagan (núcleo del calor con curvatura) y SABR con ρ ≠ 0;
  métrica de Bures–Wasserstein y comparación con la afín-invariante; geodésicas de Schwarzschild
  (precesión del perihelio); HMC con integrador leapfrog; difusiones hipoelípticas y geometría
  subriemanniana (Heisenberg).

## Mapa

| Ruta | Responsabilidad | Capítulo |
|---|---|---|
| `geodif/tensors.py` | Componentes co/contravariantes, cambio de base, subir/bajar índices, ∧ | 5 |
| `geodif/riemann.py` | Christoffel, Riemann/Ricci/escalar (diferencias finitas), geodésicas, transporte paralelo, Laplace–Beltrami; métricas de esfera, Poincaré, Schwarzschild | 6, 7, 10 |
| `geodif/functional.py` | Operadores de covarianza (Nyström), Karhunen–Loève (browniano, puente, OU), Cameron–Martin–Girsanov, riesgo entrópico y su dual, CVaR (Rockafellar–Uryasev y dual) | 2, 4, B |
| `geodif/physics.py` | Boosts de Lorentz, rotación de Thomas–Wigner, tensor de Faraday e invariantes, Euler simpléctico vs explícito, leapfrog | 9, 10, B |
| `geodif/information.py` | Métrica de Fisher (cuadratura), Fisher–Rao de normales y de covarianzas, KL, gradiente natural | 11 |
| `geodif/stochastic.py` | Itô vs Stratonovich, browniano en S^{d−1} (Euler proyectado), métrica de una difusión, Varadhan | 12 |
| `geodif/finance.py` | Markowitz covariante y reempaquetado, variedad SPD (distancia, geodésica, Karcher), BBF, SABR β=ρ=0 por geodésica hiperbólica | 13 |
| `geodif/plotting.py` | `setup()`, `save()`, paleta `SERIES` | figuras |
| `scripts/generar_figuras.py` | Regenera `figuras/f01`–`f06` | — |
| `latex/` | `main.tex` + `capitulos/NN_*.tex`; figuras desde `../figuras` | — |

## Comandos (desde `apuntes_geometria/`)

```bash
pip install -r requirements.txt
pytest tests                                   # ~5 s; deben pasar siempre (job CI «Tests de los apuntes de geometría»)
python scripts/generar_figuras.py              # → figuras/*.png
cd latex && latexmk -pdf main.tex              # → latex/main.pdf (comprometer el PDF)
```

## Reglas

1. Todo resultado nuevo con contenido numérico: sección en el capítulo LaTeX (con `\label`) + función con
   docstring que cite «apuntes, teor./prop./ej./ec. N.M» o «§N.M» con la numeración **real** del PDF
   (compruébala en `latex/main.aux` tras compilar) + test contra valor cerrado o identidad (Monte Carlo:
   tolerancia `4·stderr`) + recuadro `codigo` en el capítulo que nombre la función.
   Todo ejercicio nuevo lleva su solución en `capitulos/B_soluciones.tex` (y test si es numérica).
   Todo teorema o proposición nuevo va seguido de un recuadro `explicacion`, y todo símbolo nuevo se añade a
   `capitulos/00b_notacion.tex` con `\nota{símbolo}{lectura}{tipo}{definición + ejemplo}{dónde}` (autocontenida; si choca con otro uso, también a «Homonimias»).
2. Si insertas teoremas/ecuaciones antes de otros, revisa las citas de los docstrings: la numeración cambia.
3. Sólo numpy/scipy/matplotlib. Vectorizar sobre trayectorias; nada de bucles por trayectoria (los bucles
   en el tiempo o sobre strikes son aceptables).
4. Convenios fijos: cambio de base `e'_j = A^i_j e_i` (columnas de `A` = base nueva); Riemann
   `R(∂_j,∂_k)∂_i = R^l_{ijk} ∂_l`; signatura `(−,+,+,+)`, `c = 1`.
5. Figuras: `plotting.setup()/save()`, paleta `SERIES` en orden fijo, nunca doble eje Y; regenerarlas y
   comprometerlas junto con el código. Recompilar `latex/main.pdf` (sin referencias rotas) y comprometerlo.
6. Nivel: 4.º de grado / máster. Enunciados precisos; demostraciones completas cuando son cortas, «Idea» o
   «Esquema» cuando no, y referencia bibliográfica en `capitulos/bibliografia.tex`.
