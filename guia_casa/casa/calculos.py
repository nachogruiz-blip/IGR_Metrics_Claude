"""Cálculos domésticos citados en la «Guía práctica de la casa» (PDF en ``latex/main.pdf``).

Cada función cita la sección de la guía donde se explica («guía §N»). Sólo biblioteca estándar.
Los valores por defecto son órdenes de magnitud razonables para una vivienda española; el
fabricante (bote de pintura, caja de suelo, ficha de la bomba de calor) manda sobre ellos.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

# --------------------------------------------------------------------------- electricidad (guía §7)

#: Conductividad del cobre en m/(Ω·mm²): 56 a 20 °C, 48 a 70 °C (cable PVC a plena carga), 44 a 90 °C.
COPPER_CONDUCTIVITY = {20: 56.0, 70: 48.0, 90: 44.0}

#: Secciones comerciales de cable (mm²).
STANDARD_SECTIONS = (1.5, 2.5, 4.0, 6.0, 10.0, 16.0, 25.0, 35.0)


@dataclass(frozen=True)
class Circuit:
    code: str
    use: str
    section_mm2: float
    breaker_a: int


#: Circuitos de una vivienda de electrificación básica (REBT, ITC-BT-25, tabla 1). Guía §7.3.
CIRCUITS = {
    "C1": Circuit("C1", "iluminación", 1.5, 10),
    "C2": Circuit("C2", "tomas de uso general y frigorífico", 2.5, 16),
    "C3": Circuit("C3", "cocina y horno", 6.0, 25),
    "C4": Circuit("C4", "lavadora, lavavajillas y termo eléctrico", 4.0, 20),
    "C5": Circuit("C5", "tomas de baño y auxiliares de cocina", 2.5, 16),
}


def current(power_w: float, voltage: float = 230.0, power_factor: float = 1.0) -> float:
    """Intensidad monofásica I = P / (V·cos φ) en amperios. Guía §7.1."""
    if voltage <= 0 or not 0 < power_factor <= 1:
        raise ValueError("tensión > 0 y 0 < cos φ ≤ 1")
    return power_w / (voltage * power_factor)


def voltage_drop(length_m: float, current_a: float, section_mm2: float,
                 conductivity: float = COPPER_CONDUCTIVITY[70]) -> float:
    """Caída de tensión monofásica ΔV = 2·L·I / (γ·S) en voltios (ida y vuelta, cos φ = 1). Guía §7.6."""
    return 2.0 * length_m * current_a / (conductivity * section_mm2)


def min_section(length_m: float, current_a: float, voltage: float = 230.0, max_drop: float = 0.03,
                conductivity: float = COPPER_CONDUCTIVITY[70]) -> float:
    """Menor sección comercial con caída ≤ ``max_drop``·V (3 % en viviendas, ITC-BT-19). Guía §7.6.

    Sólo mira la caída de tensión: la sección final es la mayor entre ésta y la del circuito (tabla C1–C5).
    """
    needed = 2.0 * length_m * current_a / (conductivity * max_drop * voltage)
    for s in STANDARD_SECTIONS:
        if s >= needed:
            return s
    raise ValueError(f"hace falta más de {STANDARD_SECTIONS[-1]} mm²: consulta a un instalador")


def simultaneous_power(loads_w: list[float] | tuple[float, ...], simultaneity: float = 1.0) -> float:
    """Potencia simultánea Σ P_i · k en vatios; si supera la contratada, salta el ICP/limitador. Guía §7.2."""
    if not 0 < simultaneity <= 1:
        raise ValueError("0 < k ≤ 1")
    return sum(loads_w) * simultaneity


def energy_cost(power_w: float, hours: float, price_kwh: float) -> float:
    """Coste de la energía E = P·t (kWh) por su precio: P[W]·h/1000·€/kWh. Guía §7.2."""
    return power_w * hours / 1000.0 * price_kwh


# --------------------------------------------------------------------------- gas (guía §9)

def gas_m3_to_kwh(m3: float, conversion_factor: float = 11.7) -> float:
    """kWh facturados = m³ medidos × factor de conversión (≈ 10,5–12 kWh/m³; viene en tu factura). Guía §9.6."""
    return m3 * conversion_factor


# --------------------------------------------------------------------------- climatización (guía §10)

KCAL_PER_KWH = 859.845


def kw_to_frigorias(kw: float) -> float:
    """Potencia frigorífica en frigorías/h: 1 kW = 860 frig/h (1 frigoría = 1 kcal extraída). Guía §10.2."""
    return kw * KCAL_PER_KWH


def cooling_power_estimate(area_m2: float, w_per_m2: float = 100.0) -> float:
    """Estimación de potencia de frío P ≈ A·q (q ≈ 80–130 W/m² según orientación y aislamiento), en W. Guía §10.2."""
    return area_m2 * w_per_m2


def heat_pump_electricity(heat_kwh: float, scop: float) -> float:
    """Electricidad que gasta una bomba de calor para entregar ``heat_kwh``: E = Q / SCOP. Guía §10.4."""
    if scop <= 0:
        raise ValueError("SCOP > 0")
    return heat_kwh / scop


def heating_cost_comparison(heat_kwh: float, scop: float, price_elec: float,
                            boiler_efficiency: float, price_gas: float) -> dict[str, float]:
    """Coste anual de aerotermia (Q/SCOP·p_e) frente a caldera de gas (Q/η·p_g) y ahorro. Guía §10.4."""
    heat_pump = heat_pump_electricity(heat_kwh, scop) * price_elec
    boiler = heat_kwh / boiler_efficiency * price_gas
    return {"aerotermia": heat_pump, "caldera": boiler, "ahorro": boiler - heat_pump}


# --------------------------------------------------------------------------- humedades (guía §11)

def dew_point(temp_c: float, rel_humidity: float) -> float:
    """Punto de rocío (fórmula de Magnus, a = 17,62, b = 243,12 °C), en °C. Guía §11.2.

    Si una superficie está más fría que el punto de rocío del aire, el vapor condensa en ella.
    """
    if not 0 < rel_humidity <= 1:
        raise ValueError("humedad relativa en (0, 1]")
    a, b = 17.62, 243.12
    g = math.log(rel_humidity) + a * temp_c / (b + temp_c)
    return b * g / (a - g)


def condensation_risk(surface_temp_c: float, air_temp_c: float, rel_humidity: float) -> bool:
    """¿Condensa el aire (T, HR) sobre una superficie a ``surface_temp_c``? Guía §11.2."""
    return surface_temp_c <= dew_point(air_temp_c, rel_humidity)


# --------------------------------------------------------------------------- fontanería (guía §8)

def bar_to_mca(bar: float) -> float:
    """Presión en metros de columna de agua: 1 bar = 10,197 m c.a. Guía §8.1."""
    return bar * 100_000 / (1000 * 9.80665)


def flow_rate(litres: float, seconds: float) -> float:
    """Caudal por la prueba del cubo, en L/min. Guía §8.1."""
    return litres / seconds * 60.0


def drain_drop(length_m: float, slope: float = 0.02) -> float:
    """Desnivel que debe tener un desagüe: h = L·pendiente, en metros (pendiente 1–4 %, típica 2 %). Guía §8.6."""
    return length_m * slope


# --------------------------------------------------------------------------- pintura y suelos (guía §15–17)

def wall_area(perimeter_m: float, height_m: float, openings_m2: float = 0.0) -> float:
    """Superficie de paredes a pintar: perímetro × altura − huecos (puertas, ventanas), en m². Guía §15.3."""
    area = perimeter_m * height_m - openings_m2
    if area < 0:
        raise ValueError("los huecos superan la superficie")
    return area


def paint_litres(area_m2: float, coats: int = 2, coverage_m2_per_l: float = 10.0, waste: float = 0.10) -> float:
    """Litros de pintura: A · manos / rendimiento · (1 + merma). Guía §15.3."""
    return area_m2 * coats / coverage_m2_per_l * (1.0 + waste)


def cans_needed(litres: float, can_size_l: float) -> int:
    """Número de botes de ``can_size_l`` litros para cubrir ``litres``. Guía §15.3."""
    return math.ceil(litres / can_size_l - 1e-9)


def floor_boxes(area_m2: float, box_m2: float, waste: float = 0.08) -> int:
    """Cajas de suelo: ⌈A·(1+merma)/m² por caja⌉; merma 5–10 % recto, 10–15 % en diagonal. Guía §16.2."""
    return math.ceil(area_m2 * (1.0 + waste) / box_m2 - 1e-9)


def tiles_needed(area_m2: float, tile_w_cm: float, tile_h_cm: float, joint_mm: float = 2.0,
                 waste: float = 0.10) -> int:
    """Piezas de azulejo: A / ((w+j)(h+j)) · (1+merma), redondeado hacia arriba. Guía §14.5."""
    cell = (tile_w_cm / 100 + joint_mm / 1000) * (tile_h_cm / 100 + joint_mm / 1000)
    return math.ceil(area_m2 / cell * (1.0 + waste) - 1e-9)


def skirting_pieces(perimeter_m: float, door_widths_m: tuple[float, ...] = (), piece_length_m: float = 2.4,
                    waste: float = 0.10) -> int:
    """Tiras de rodapié: (perímetro − puertas)·(1+merma) / longitud de tira. Guía §17.2."""
    run = perimeter_m - sum(door_widths_m)
    return math.ceil(run * (1.0 + waste) / piece_length_m - 1e-9)


def miter_angle(corner_deg: float = 90.0) -> float:
    """Ángulo de corte a inglete de cada pieza para una esquina de ``corner_deg`` grados: la mitad. Guía §17.3."""
    if not 0 < corner_deg < 360:
        raise ValueError("ángulo en (0, 360)")
    return corner_deg / 2.0 if corner_deg <= 180 else (360.0 - corner_deg) / 2.0


def miter_saw_setting(corner_deg: float = 90.0) -> float:
    """Lectura en la escala de una ingletadora (0° = corte recto) para esa esquina: 90° − mitad. Guía §17.3."""
    return 90.0 - miter_angle(corner_deg)


# --------------------------------------------------------------------------- albañilería (guía §13–14)

#: Taco (mm) → (broca en mm, tornillo recomendado en mm). Guía §13.4.
PLUGS = {5: (5, 3.5), 6: (6, 4.0), 8: (8, 5.0), 10: (10, 6.0), 12: (12, 8.0)}


def drill_depth(plug_length_mm: float, margin_mm: float = 5.0) -> float:
    """Profundidad del agujero: longitud del taco + margen para el polvo (≈ 5 mm). Guía §13.4."""
    return plug_length_mm + margin_mm


def mortar_materials(volume_m3: float, sand_ratio: float = 4.0, dry_factor: float = 1.3,
                     cement_density: float = 1400.0, bag_kg: float = 25.0) -> dict[str, float]:
    """Materiales para ``volume_m3`` de mortero 1:``sand_ratio`` (en volumen). Guía §14.2.

    Volumen seco = 1,3·V (los huecos de la arena se llenan); cemento = seco/(1+r), arena = seco·r/(1+r).
    """
    dry = volume_m3 * dry_factor
    cement_m3 = dry / (1.0 + sand_ratio)
    cement_kg = cement_m3 * cement_density
    return {
        "cemento_kg": cement_kg,
        "sacos": math.ceil(cement_kg / bag_kg - 1e-9),
        "arena_m3": dry * sand_ratio / (1.0 + sand_ratio),
    }


# --------------------------------------------------------------------------- alquiler (guía §4)

def rental_guarantees(monthly_rent: float) -> dict[str, float]:
    """Fianza legal (1 mensualidad, art. 36.1 LAU) y garantía adicional máxima (2 mensualidades, art. 36.5). Guía §4.2."""
    return {"fianza": monthly_rent, "garantia_adicional_max": 2 * monthly_rent,
            "total_max": 3 * monthly_rent}


# --------------------------------------------------------------------------- fotovoltaica (guía §20)

def pv_annual_yield(kwp: float, peak_sun_hours: float = 4.5, performance_ratio: float = 0.80) -> float:
    """Producción anual E = P_pico · HSP · 365 · PR, en kWh (HSP ≈ 3,8–5,5 en España; PR ≈ 0,75–0,85). Guía §20.2."""
    if not 0 < performance_ratio <= 1:
        raise ValueError("0 < PR ≤ 1")
    return kwp * peak_sun_hours * 365.0 * performance_ratio


def panels_needed(target_wp: float, panel_wp: float = 450.0) -> int:
    """Número de módulos para llegar a ``target_wp`` vatios pico. Guía §20.2."""
    return math.ceil(target_wp / panel_wp - 1e-9)


def pv_savings(production_kwh: float, self_consumption: float, price_buy: float, price_surplus: float,
               compensation_cap: float | None = None) -> dict[str, float]:
    """Ahorro anual: autoconsumo·p_compra + excedentes·p_compensación (con tope opcional). Guía §20.3.

    En la compensación simplificada (RD 244/2019) los excedentes sólo descuentan el término de energía:
    ``compensation_cap`` es ese importe (€/año) si quieres aplicarlo.
    """
    if not 0 <= self_consumption <= 1:
        raise ValueError("0 ≤ fracción autoconsumida ≤ 1")
    own = production_kwh * self_consumption
    surplus = production_kwh - own
    comp = surplus * price_surplus
    if compensation_cap is not None:
        comp = min(comp, compensation_cap)
    return {"autoconsumo_kwh": own, "excedentes_kwh": surplus, "ahorro_autoconsumo": own * price_buy,
            "compensacion": comp, "ahorro_total": own * price_buy + comp}


def simple_payback(cost: float, annual_savings: float) -> float:
    """Años de retorno simple: inversión / ahorro anual. Guía §20.3."""
    if annual_savings <= 0:
        raise ValueError("el ahorro anual debe ser positivo")
    return cost / annual_savings


# --------------------------------------------------------------------------- jardín y piscina (guía §22)

def pool_volume(length_m: float, width_m: float, depth_min_m: float, depth_max_m: float | None = None) -> float:
    """Volumen de una piscina rectangular con profundidad media (mín+máx)/2, en m³. Guía §22.3."""
    depth = depth_min_m if depth_max_m is None else (depth_min_m + depth_max_m) / 2.0
    return length_m * width_m * depth


def pool_dose_grams(volume_m3: float, delta_ppm: float, active_fraction: float = 1.0) -> float:
    """Gramos de producto para subir ``delta_ppm`` (1 ppm = 1 g/m³) con riqueza ``active_fraction``. Guía §22.3."""
    if not 0 < active_fraction <= 1:
        raise ValueError("0 < riqueza ≤ 1")
    return volume_m3 * delta_ppm / active_fraction


def filtration_hours(volume_m3: float, pump_m3_per_h: float, turnovers: float = 1.0) -> float:
    """Horas de depuradora para recircular el volumen ``turnovers`` veces: n·V/Q. Guía §22.3."""
    return turnovers * volume_m3 / pump_m3_per_h


def salt_needed_kg(volume_m3: float, target_g_per_l: float = 4.0, current_g_per_l: float = 0.0) -> float:
    """Sal para un clorador salino: V·(objetivo − actual) en kg (1 g/L = 1 kg/m³). Guía §22.3."""
    return max(0.0, volume_m3 * (target_g_per_l - current_g_per_l))


def irrigation_litres(area_m2: float, litres_per_m2: float) -> float:
    """Agua de riego: superficie × dosis (césped en verano ≈ 4–6 L/m² y día). Guía §22.1."""
    return area_m2 * litres_per_m2


# --------------------------------------------------------------------------- accesibilidad (guía §24)

def max_ramp_slope(length_m: float, accessible: bool = True) -> float:
    """Pendiente máxima de una rampa (CTE DB SUA 1, §4.3.1): accesible 10 % (<3 m), 8 % (<6 m), 6 %; general 12 %. Guía §24.2."""
    if not accessible:
        return 0.12
    if length_m < 3:
        return 0.10
    if length_m < 6:
        return 0.08
    return 0.06


def ramp_length(height_m: float, accessible: bool = True) -> float:
    """Longitud mínima de rampa para salvar ``height_m`` respetando la pendiente máxima de su tramo. Guía §24.2."""
    for slope in ((0.10, 0.08, 0.06) if accessible else (0.12,)):
        length = height_m / slope
        if max_ramp_slope(length, accessible) >= slope - 1e-12:
            return length
    return height_m / 0.06
