# AGENTS.md — guía práctica de la casa

Guía para agentes de IA (y personas) que modifiquen `guia_casa/`. Proyecto **independiente** del resto
del repo: dependencias propias (`requirements.txt`, sólo `pytest`; la librería usa la biblioteca estándar),
tests propios. Documentación y salidas en **español**; identificadores en inglés. `CLAUDE.md` es un enlace
a este archivo.

## Estado (actualiza esta sección al terminar cada tarea)

- **Hecho (v1.0, dic. 2026)**: PDF de 79 págs. (`latex/main.pdf`): introducción + 18 capítulos en 3 partes
  (la casa ante la ley: documentos y compraventa, seguros, alquiler, comunidad, situaciones problemáticas;
  instalaciones: electricidad, fontanería, gas natural, climatización y aerotermia, humedades; bricolaje:
  herramientas, taladrar, albañilería, pintura, suelos, rodapiés, muebles, puertas/ventanas/persianas) +
  calendario de mantenimiento + fórmulas + glosario + normativa. 6 figuras TikZ/pgfplots (sin PNG).
  Paquete `casa/` (un módulo, `calculos.py`, 26 funciones y 4 tablas), `scripts/calculadoras.py` con 12
  subórdenes; 30 tests (< 1 s, sin red).
- **Pendiente / ideas**: capítulo de energía solar fotovoltaica de autoconsumo (dimensionado, compensación
  de excedentes, legalización); domótica y redes (wifi, cableado, PLC); jardín, piscina y riego; seguridad
  (alarmas, cámaras y protección de datos); accesibilidad (rampas, baños adaptados, ayudas); ejercicios
  resueltos de cálculo; fotografías o ilustraciones de paso a paso.

## Mapa

| Ruta | Responsabilidad |
|---|---|
| `casa/calculos.py` | Electricidad (intensidad, caída de tensión, sección, potencia simultánea, coste, tabla C1–C5), gas (m³→kWh), clima (frigorías, potencia de frío, bomba de calor vs caldera), punto de rocío, fontanería (bar→m c.a., caudal, pendiente), pintura, suelos, azulejos, rodapiés, ingletes, tacos, mortero, fianza |
| `scripts/calculadoras.py` | CLI con `argparse`: `pintura`, `suelo`, `azulejos`, `rodapie`, `inglete`, `cable`, `rocio`, `frio`, `aerotermia`, `gas`, `mortero`, `fianza` |
| `tests/test_calculos.py` | Ejemplos resueltos de la guía contra sus valores |
| `tests/test_documento.py` | Coherencia LaTeX ↔ librería: todos los capítulos incluidos, toda función citada existe, toda función pública aparece en el apéndice B, `\ref` resueltas, aviso legal presente; CLI |
| `latex/main.tex` | Preámbulo, recuadros (`clave`, `peligro`, `truco`, `legal`, `pasos{…}`, `codigo`) y orden de capítulos |
| `latex/capitulos/NN_*.tex` | Un archivo por capítulo; `A_`, `B_`, `C_` apéndices; `bibliografia.tex` normativa |

## Comandos (desde `guia_casa/`)

```bash
pip install -r requirements.txt
pytest tests                                   # < 1 s; deben pasar siempre (job CI «Tests de la guía de la casa»)
python scripts/calculadoras.py --help
cd latex && latexmk -pdf main.tex              # → latex/main.pdf (comprometer el PDF)
```

## Reglas

1. **Ámbito**: normativa española. Cada afirmación legal cita la norma y artículo (`\begin{legal}`) y, si
   puede cambiar (índices, ayudas, umbrales), lo dice y remite a comprobar la vigencia. Fecha de referencia
   en la portada: actualízala si revisas normativa.
2. **Seguridad primero**: todo procedimiento con riesgo (electricidad, gas, altura, químicos, amianto,
   estructura) lleva un recuadro `peligro` y dice qué está reservado a profesionales habilitados. Nunca
   instrucciones para manipular la instalación de gas.
3. Todo cálculo nuevo: función en `casa/calculos.py` con docstring que cite «Guía §N.M» con la numeración
   **real** del PDF (compruébala en `latex/main.toc` tras compilar) + recuadro `codigo` en el capítulo con
   un ejemplo + fila en `capitulos/B_formulas.tex` + test con el valor del ejemplo (+ subcomando del CLI si
   es de uso frecuente, con su caso en `test_cli`).
4. Sólo biblioteca estándar en `casa/`. Nada de red en tests.
5. Figuras: TikZ/pgfplots dentro del LaTeX; paleta de `main.tex` (`azul`, `rojo`, `verde`, `ambar`, `fondo`).
6. Recompilar `latex/main.pdf` sin referencias rotas ni `Overfull` y comprometerlo. Si insertas secciones,
   revisa las citas «Guía §» de los docstrings.
7. Es material divulgativo: mantener el aviso de la portada y el del README.

## Recetas

- **Nuevo capítulo**: `latex/capitulos/NN_nombre.tex` con `\chapter{…}\label{cap:nombre}`, `\input` en
  `main.tex` en su parte, una línea en la estructura de `01_introduccion.tex` y en el Estado de arriba.
- **Nueva tarea de mantenimiento periódica**: fila en `A_mantenimiento.tex`.
- **Nuevo término**: entrada en `C_glosario.tex` (orden alfabético).
