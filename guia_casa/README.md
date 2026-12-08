# Guía práctica de la casa

PDF divulgativo (**[latex/main.pdf](latex/main.pdf)**, 97 págs.) con lo que conviene saber de una vivienda en
España, por capítulos, y un pequeño paquete Python con las cuentas habituales.

> Material divulgativo: no sustituye a un abogado, perito, técnico o instalador habilitado. La normativa
> citada es la vigente a diciembre de 2026; compruébala antes de actuar.

## Contenido del PDF

| Parte | Capítulos |
|---|---|
| I. La casa ante la ley | Documentos, compraventa e impuestos · Seguros del hogar (coberturas, infraseguro, Consorcio, partes) · Alquiler (LAU: duración, fianza, averías, desahucio) · Comunidad de propietarios (LPH: mayorías, derramas, obras) · Situaciones problemáticas (fugas, olor a gas, apagón, incendio, robo, ocupación, cerrajeros, humedades del vecino, plagas, reclamaciones) |
| II. Instalaciones | Electricidad básica (cuadro, diferencial, circuitos, cambiar enchufes, sección de cable) · Fontanería (grifos, cisterna, atascos, silicona, termo) · Gas natural (revisiones, caldera, CO, factura) · Aire acondicionado, calefacción y aerotermia · Humedades, ventilación y aislamiento |
| III. Bricolaje y reformas | Caja de herramientas · Hacer agujeros y colgar (paredes, brocas, tacos) · Albañilería básica (mortero, grietas, azulejos, pladur) · Pintura de paredes · Suelos (flotante, pintura, barnizado) · Rodapiés y molduras (ingletes) · Montar muebles · Puertas, ventanas, persianas y cerraduras |
| IV. Más allá de lo básico | Placas solares de autoconsumo (producción, ahorro, compensación, legalización, autoconsumo colectivo) · Domótica, internet y redes (wifi, mesh, PLC, Matter, seguridad del router) · Jardín, riego y piscina · Seguridad: alarmas, cámaras y protección de datos, cerramientos · Accesibilidad (derechos frente a la comunidad, rampas, baño adaptado, ayudas) |
| Apéndices | Calendario de mantenimiento · Fórmulas y calculadoras · Glosario · Ejercicios resueltos · Normativa y fuentes |

## Calculadoras

```bash
cd guia_casa
python scripts/calculadoras.py pintura --perimetro 16 --altura 2.5 --huecos 3.5   # litros y botes
python scripts/calculadoras.py rocio --temperatura 20 --humedad 65 --superficie 12 # ¿condensa?
python scripts/calculadoras.py cable --potencia 3680 --longitud 25                 # sección por caída de tensión
python scripts/calculadoras.py aerotermia --demanda 8000 --scop 3.5 --precio-luz 0.16 --precio-gas 0.09
python scripts/calculadoras.py solar --kwp 4 --precio-luz 0.16 --precio-excedente 0.06 --coste 5000
python scripts/calculadoras.py --help                                              # todas las órdenes
```

## Desarrollo

```bash
pip install -r requirements.txt
pytest tests                       # cálculos + coherencia LaTeX ↔ librería
cd latex && latexmk -pdf main.tex  # requiere TeX Live (latex-extra, lang-spanish, pictures)
```

Instrucciones para agentes: [AGENTS.md](AGENTS.md).
