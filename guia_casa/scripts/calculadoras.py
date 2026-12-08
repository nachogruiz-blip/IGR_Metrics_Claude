"""Calculadoras de la «Guía práctica de la casa» (funciones de ``casa.calculos``).

  python scripts/calculadoras.py pintura --perimetro 16 --altura 2.5 --huecos 3.5 --bote 4
  python scripts/calculadoras.py suelo --superficie 18.5 --caja 2.22 --merma 8
  python scripts/calculadoras.py azulejos --superficie 6 --ancho 30 --alto 60 --junta 2
  python scripts/calculadoras.py rodapie --perimetro 18 --puertas 0.8 0.8 --tira 2.4
  python scripts/calculadoras.py inglete --esquina 135
  python scripts/calculadoras.py cable --potencia 3680 --longitud 25
  python scripts/calculadoras.py rocio --temperatura 20 --humedad 65 --superficie 12
  python scripts/calculadoras.py frio --superficie 20 --w-m2 100
  python scripts/calculadoras.py aerotermia --demanda 8000 --scop 3.5 --precio-luz 0.16 --rendimiento 92 --precio-gas 0.09
  python scripts/calculadoras.py gas --m3 85 --factor 11.7
  python scripts/calculadoras.py mortero --litros 100 --proporcion 4
  python scripts/calculadoras.py fianza --renta 900
  python scripts/calculadoras.py solar --kwp 4 --hsp 4.5 --autoconsumo 40 --precio-luz 0.16 --precio-excedente 0.06 --coste 5000
  python scripts/calculadoras.py piscina --largo 8 --ancho 4 --prof-min 1.2 --prof-max 1.8 --bomba 8 --subir-cloro 2 --riqueza 65
  python scripts/calculadoras.py rampa --altura 0.4
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from casa import calculos as c  # noqa: E402


def fmt(x: float, dec: int = 2) -> str:
    """Número con coma decimal y punto de miles (estilo español)."""
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def main(argv: list[str] | None = None) -> list[str]:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("pintura", help="litros y botes para pintar una habitación (guía §15.3)")
    p.add_argument("--perimetro", type=float, required=True, help="m")
    p.add_argument("--altura", type=float, required=True, help="m")
    p.add_argument("--huecos", type=float, default=0.0, help="m² de puertas y ventanas")
    p.add_argument("--manos", type=int, default=2)
    p.add_argument("--rendimiento", type=float, default=10.0, help="m²/L por mano")
    p.add_argument("--bote", type=float, default=4.0, help="litros por bote")

    s = sub.add_parser("suelo", help="cajas de tarima/laminado/vinílico (guía §16.2)")
    s.add_argument("--superficie", type=float, required=True)
    s.add_argument("--caja", type=float, required=True, help="m² por caja")
    s.add_argument("--merma", type=float, default=8.0, help="%%")

    t = sub.add_parser("azulejos", help="piezas de azulejo (guía §14.5)")
    t.add_argument("--superficie", type=float, required=True)
    t.add_argument("--ancho", type=float, required=True, help="cm")
    t.add_argument("--alto", type=float, required=True, help="cm")
    t.add_argument("--junta", type=float, default=2.0, help="mm")
    t.add_argument("--merma", type=float, default=10.0, help="%%")

    r = sub.add_parser("rodapie", help="tiras de rodapié (guía §17.2)")
    r.add_argument("--perimetro", type=float, required=True)
    r.add_argument("--puertas", type=float, nargs="*", default=[], help="anchos de puerta en m")
    r.add_argument("--tira", type=float, default=2.4, help="longitud de la tira en m")

    i = sub.add_parser("inglete", help="ángulo de corte para una esquina (guía §17.3)")
    i.add_argument("--esquina", type=float, default=90.0, help="grados")

    k = sub.add_parser("cable", help="intensidad, caída de tensión y sección (guía §7.6)")
    k.add_argument("--potencia", type=float, required=True, help="W")
    k.add_argument("--longitud", type=float, required=True, help="m (sólo ida)")
    k.add_argument("--tension", type=float, default=230.0)

    d = sub.add_parser("rocio", help="punto de rocío y riesgo de condensación (guía §11.2)")
    d.add_argument("--temperatura", type=float, required=True, help="°C del aire")
    d.add_argument("--humedad", type=float, required=True, help="%% de humedad relativa")
    d.add_argument("--superficie", type=float, help="°C de la pared o el cristal")

    f = sub.add_parser("frio", help="potencia de aire acondicionado (guía §10.2)")
    f.add_argument("--superficie", type=float, required=True)
    f.add_argument("--w-m2", type=float, default=100.0)

    a = sub.add_parser("aerotermia", help="coste anual frente a caldera de gas (guía §10.4)")
    a.add_argument("--demanda", type=float, required=True, help="kWh de calor al año")
    a.add_argument("--scop", type=float, required=True)
    a.add_argument("--precio-luz", type=float, required=True, help="€/kWh")
    a.add_argument("--rendimiento", type=float, default=92.0, help="%% de la caldera")
    a.add_argument("--precio-gas", type=float, required=True, help="€/kWh")

    g = sub.add_parser("gas", help="m³ del contador a kWh facturados (guía §9.6)")
    g.add_argument("--m3", type=float, required=True)
    g.add_argument("--factor", type=float, default=11.7, help="kWh/m³ (en tu factura)")

    m = sub.add_parser("mortero", help="cemento y arena para un mortero 1:r (guía §14.2)")
    m.add_argument("--litros", type=float, required=True)
    m.add_argument("--proporcion", type=float, default=4.0)

    z = sub.add_parser("fianza", help="fianza y garantía adicional máxima de un alquiler (guía §4.2)")
    z.add_argument("--renta", type=float, required=True, help="€/mes")

    pv = sub.add_parser("solar", help="producción, ahorro y retorno de placas de autoconsumo (guía §20.2–20.3)")
    pv.add_argument("--kwp", type=float, required=True)
    pv.add_argument("--hsp", type=float, default=4.5, help="horas solares pico")
    pv.add_argument("--pr", type=float, default=0.80, help="rendimiento global")
    pv.add_argument("--modulo", type=float, default=450.0, help="Wp por módulo")
    pv.add_argument("--autoconsumo", type=float, default=40.0, help="%% de la producción autoconsumida")
    pv.add_argument("--precio-luz", type=float, required=True, help="€/kWh")
    pv.add_argument("--precio-excedente", type=float, required=True, help="€/kWh")
    pv.add_argument("--coste", type=float, help="€ de la instalación")

    pi = sub.add_parser("piscina", help="volumen, filtración y dosis de cloro (guía §22.3)")
    pi.add_argument("--largo", type=float, required=True)
    pi.add_argument("--ancho", type=float, required=True)
    pi.add_argument("--prof-min", type=float, required=True)
    pi.add_argument("--prof-max", type=float)
    pi.add_argument("--bomba", type=float, help="m³/h de la depuradora")
    pi.add_argument("--subir-cloro", type=float, help="ppm a subir")
    pi.add_argument("--riqueza", type=float, default=100.0, help="%% de cloro activo del producto")

    ra = sub.add_parser("rampa", help="longitud y pendiente de una rampa accesible (guía §24.2)")
    ra.add_argument("--altura", type=float, required=True, help="m a salvar")

    x = ap.parse_args(argv)
    out: list[str] = []
    if x.cmd == "pintura":
        area = c.wall_area(x.perimetro, x.altura, x.huecos)
        litres = c.paint_litres(area, x.manos, x.rendimiento)
        out += [f"Superficie: {fmt(area)} m²",
                f"Pintura ({x.manos} manos, {fmt(x.rendimiento, 0)} m²/L, +10 %): {fmt(litres)} L",
                f"Botes de {fmt(x.bote, 1)} L: {c.cans_needed(litres, x.bote)}"]
    elif x.cmd == "suelo":
        out.append(f"Cajas: {c.floor_boxes(x.superficie, x.caja, x.merma / 100)}")
    elif x.cmd == "azulejos":
        out.append(f"Piezas: {c.tiles_needed(x.superficie, x.ancho, x.alto, x.junta, x.merma / 100)}")
    elif x.cmd == "rodapie":
        out.append(f"Tiras de {fmt(x.tira, 1)} m: {c.skirting_pieces(x.perimetro, tuple(x.puertas), x.tira)}")
    elif x.cmd == "inglete":
        out += [f"Corte de cada pieza respecto al canto: {fmt(c.miter_angle(x.esquina), 1)}°",
                f"En la escala de la ingletadora (0° = recto): {fmt(c.miter_saw_setting(x.esquina), 1)}°"]
    elif x.cmd == "cable":
        amps = c.current(x.potencia, x.tension)
        sec = c.min_section(x.longitud, amps, x.tension)
        drop = c.voltage_drop(x.longitud, amps, sec)
        out += [f"Intensidad: {fmt(amps)} A",
                f"Sección mínima por caída de tensión (3 %): {fmt(sec, 1)} mm²",
                f"Caída con esa sección: {fmt(drop)} V ({fmt(100 * drop / x.tension)} %)",
                "Usa además la sección mínima del circuito (C1 1,5; C2/C5 2,5; C4 4; C3 6 mm²)."]
    elif x.cmd == "rocio":
        dp = c.dew_point(x.temperatura, x.humedad / 100)
        out.append(f"Punto de rocío: {fmt(dp, 1)} °C")
        if x.superficie is not None:
            risk = c.condensation_risk(x.superficie, x.temperatura, x.humedad / 100)
            out.append("Condensa sobre esa superficie." if risk else "No condensa sobre esa superficie.")
    elif x.cmd == "frio":
        w = c.cooling_power_estimate(x.superficie, x.w_m2)
        out.append(f"Potencia de frío: {fmt(w / 1000)} kW ≈ {fmt(c.kw_to_frigorias(w / 1000), 0)} frig/h")
    elif x.cmd == "aerotermia":
        r = c.heating_cost_comparison(x.demanda, x.scop, x.precio_luz, x.rendimiento / 100, x.precio_gas)
        out += [f"Aerotermia: {fmt(r['aerotermia'])} €/año",
                f"Caldera de gas: {fmt(r['caldera'])} €/año",
                f"Ahorro: {fmt(r['ahorro'])} €/año (sin términos fijos ni mantenimiento)"]
    elif x.cmd == "gas":
        out.append(f"Energía facturada: {fmt(c.gas_m3_to_kwh(x.m3, x.factor), 1)} kWh")
    elif x.cmd == "mortero":
        r = c.mortar_materials(x.litros / 1000, x.proporcion)
        out += [f"Cemento: {fmt(r['cemento_kg'], 1)} kg ({r['sacos']} sacos de 25 kg)",
                f"Arena: {fmt(r['arena_m3'] * 1000, 0)} L"]
    elif x.cmd == "fianza":
        r = c.rental_guarantees(x.renta)
        out += [f"Fianza legal: {fmt(r['fianza'])} €",
                f"Garantía adicional máxima: {fmt(r['garantia_adicional_max'])} €",
                f"Total máximo exigible: {fmt(r['total_max'])} €"]
    elif x.cmd == "solar":
        prod = c.pv_annual_yield(x.kwp, x.hsp, x.pr)
        r = c.pv_savings(prod, x.autoconsumo / 100, x.precio_luz, x.precio_excedente)
        out += [f"Producción: {fmt(prod, 0)} kWh/año con {c.panels_needed(x.kwp * 1000, x.modulo)} módulos",
                f"Autoconsumo: {fmt(r['autoconsumo_kwh'], 0)} kWh → {fmt(r['ahorro_autoconsumo'])} €",
                f"Excedentes: {fmt(r['excedentes_kwh'], 0)} kWh → {fmt(r['compensacion'])} €",
                f"Ahorro total: {fmt(r['ahorro_total'])} €/año"]
        if x.coste:
            out.append(f"Retorno simple: {fmt(c.simple_payback(x.coste, r['ahorro_total']), 1)} años")
    elif x.cmd == "piscina":
        vol = c.pool_volume(x.largo, x.ancho, x.prof_min, x.prof_max)
        out.append(f"Volumen: {fmt(vol, 1)} m³")
        if x.bomba:
            out.append(f"Filtración: {fmt(c.filtration_hours(vol, x.bomba), 1)} h por recirculación")
        if x.subir_cloro:
            out.append(f"Producto: {fmt(c.pool_dose_grams(vol, x.subir_cloro, x.riqueza / 100), 0)} g")
    elif x.cmd == "rampa":
        length = c.ramp_length(x.altura)
        out += [f"Longitud mínima: {fmt(length)} m",
                f"Pendiente: {fmt(100 * x.altura / length, 1)} % (máxima admitida {fmt(100 * c.max_ramp_slope(length), 0)} %)"]
    for line in out:
        print(line)
    return out


if __name__ == "__main__":
    main()
