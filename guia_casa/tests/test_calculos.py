"""Los ejemplos resueltos de la guía, contra sus valores cerrados."""
import math

import pytest

from casa import calculos as c


# ---------------------------------------------------------------- electricidad (§7)
def test_current_and_energy():
    assert c.current(3450) == pytest.approx(15.0)
    assert c.current(2300, power_factor=0.8) == pytest.approx(12.5)
    assert c.energy_cost(2000, 1.5, 0.15) == pytest.approx(0.45)
    assert c.simultaneous_power([2000, 2500, 2000, 500], 0.65) == pytest.approx(4550)
    with pytest.raises(ValueError):
        c.current(1000, power_factor=1.2)


def test_voltage_drop_and_section():
    assert c.voltage_drop(25, 16, 2.5) == pytest.approx(800 / 120)
    assert c.min_section(25, 16) == 2.5
    assert c.min_section(40, 25) == 10.0
    assert c.min_section(5, 10) == 1.5
    # La sección elegida cumple siempre el 3 % y la inmediatamente inferior no.
    for length, amps in [(25, 16), (40, 25), (60, 20), (12, 32)]:
        s = c.min_section(length, amps)
        assert c.voltage_drop(length, amps, s) <= 0.03 * 230 + 1e-9
        i = c.STANDARD_SECTIONS.index(s)
        if i > 0:
            assert c.voltage_drop(length, amps, c.STANDARD_SECTIONS[i - 1]) > 0.03 * 230
    with pytest.raises(ValueError):
        c.min_section(1000, 63)


def test_circuits_table():
    assert {k: (v.section_mm2, v.breaker_a) for k, v in c.CIRCUITS.items()} == {
        "C1": (1.5, 10), "C2": (2.5, 16), "C3": (6.0, 25), "C4": (4.0, 20), "C5": (2.5, 16)}


# ---------------------------------------------------------------- gas y clima (§9, §10)
def test_gas_and_cooling():
    assert c.gas_m3_to_kwh(85, 11.7) == pytest.approx(994.5)
    assert c.kw_to_frigorias(1) == pytest.approx(860, abs=0.5)
    assert c.kw_to_frigorias(2) == pytest.approx(1720, abs=1)
    assert c.cooling_power_estimate(20) == pytest.approx(2000)


def test_heat_pump_comparison():
    r = c.heating_cost_comparison(8000, 3.5, 0.16, 0.92, 0.09)
    assert r["aerotermia"] == pytest.approx(365.71, abs=0.01)
    assert r["caldera"] == pytest.approx(782.61, abs=0.01)
    assert r["ahorro"] == pytest.approx(r["caldera"] - r["aerotermia"])
    assert c.heat_pump_electricity(4000, 4) == pytest.approx(1000)


# ---------------------------------------------------------------- humedades (§11)
def test_dew_point():
    assert c.dew_point(20, 0.65) == pytest.approx(13.2, abs=0.05)
    assert c.dew_point(15, 1.0) == pytest.approx(15.0, abs=1e-9)  # aire saturado: rocío = temperatura
    # Monótono en la humedad.
    assert c.dew_point(20, 0.4) < c.dew_point(20, 0.6) < c.dew_point(20, 0.8)
    assert c.condensation_risk(12, 20, 0.65) and not c.condensation_risk(15, 20, 0.65)


def test_dew_point_figure_caption():
    """Pie de la figura 11.1: con aire a 21 °C, una pared a 12 °C condensa a partir de ≈ 56 %."""
    assert not c.condensation_risk(12, 21, 0.55)
    assert c.condensation_risk(12, 21, 0.57)


# ---------------------------------------------------------------- fontanería (§8)
def test_plumbing():
    assert c.bar_to_mca(3) == pytest.approx(30.59, abs=0.01)
    assert c.flow_rate(10, 60) == pytest.approx(10)
    assert c.drain_drop(3.5) == pytest.approx(0.07)


# ---------------------------------------------------------------- pintura, suelos, rodapiés (§15–17)
def test_paint():
    a = c.wall_area(16, 2.5, 3.5)
    assert a == pytest.approx(36.5)
    litres = c.paint_litres(a)
    assert litres == pytest.approx(8.03)
    assert c.cans_needed(litres, 4) == 3
    assert c.cans_needed(8.0, 4) == 2
    assert c.paint_litres(16) == pytest.approx(3.52)
    with pytest.raises(ValueError):
        c.wall_area(2, 2, 5)


def test_floor_tiles_skirting():
    assert c.floor_boxes(18.5, 2.22) == 9
    assert c.tiles_needed(6, 30, 60, 2) == 37
    assert c.skirting_pieces(18, (0.8, 0.8)) == 8


def test_miter():
    assert c.miter_angle(90) == 45
    assert c.miter_angle(135) == pytest.approx(67.5)
    assert c.miter_saw_setting(135) == pytest.approx(22.5)
    assert c.miter_saw_setting(92) == pytest.approx(44)
    assert c.miter_angle(270) == 45  # esquina exterior vista desde el otro lado
    # Las dos piezas suman la esquina.
    for corner in (60, 90, 120, 150):
        assert 2 * c.miter_angle(corner) == pytest.approx(corner)


# ---------------------------------------------------------------- albañilería y alquiler (§13, §14, §4)
def test_plugs_and_mortar():
    assert c.PLUGS[8] == (8, 5.0)
    assert all(bit == plug for plug, (bit, _) in c.PLUGS.items())
    assert c.drill_depth(30) == 35
    m = c.mortar_materials(0.1)
    assert m["cemento_kg"] == pytest.approx(36.4)
    assert m["sacos"] == 2
    assert m["arena_m3"] == pytest.approx(0.104)
    # Cemento y arena en proporción 1:r en volumen.
    cement_m3 = m["cemento_kg"] / 1400
    assert m["arena_m3"] / cement_m3 == pytest.approx(4)
    assert math.isclose(cement_m3 + m["arena_m3"], 0.13)


def test_rental_guarantees():
    assert c.rental_guarantees(900) == {"fianza": 900, "garantia_adicional_max": 1800, "total_max": 2700}


# ---------------------------------------------------------------- fotovoltaica (§20)
def test_pv():
    assert c.pv_annual_yield(4) == pytest.approx(5256)
    assert c.panels_needed(4000) == 9 and c.panels_needed(4500) == 10
    r = c.pv_savings(5256, 0.4, 0.16, 0.06)
    assert r["ahorro_autoconsumo"] == pytest.approx(336.384)
    assert r["compensacion"] == pytest.approx(189.216)
    assert r["ahorro_total"] == pytest.approx(525.6)
    assert r["autoconsumo_kwh"] + r["excedentes_kwh"] == pytest.approx(5256)
    capped = c.pv_savings(5256, 0.4, 0.16, 0.06, compensation_cap=100)
    assert capped["compensacion"] == 100
    assert c.simple_payback(5000, 525.6) == pytest.approx(9.51, abs=0.01)
    with pytest.raises(ValueError):
        c.simple_payback(5000, 0)


# ---------------------------------------------------------------- jardín y piscina (§22)
def test_pool_and_garden():
    assert c.pool_volume(8, 4, 1.2, 1.8) == pytest.approx(48)
    assert c.pool_volume(8, 4, 1.5) == pytest.approx(48)
    assert c.pool_dose_grams(48, 2, 0.65) == pytest.approx(147.69, abs=0.01)
    assert c.filtration_hours(48, 8) == pytest.approx(6)
    assert c.salt_needed_kg(48) == pytest.approx(192)
    assert c.salt_needed_kg(48, 4, 5) == 0
    assert c.irrigation_litres(60, 5) == pytest.approx(300)


# ---------------------------------------------------------------- accesibilidad (§24)
def test_ramps():
    assert c.max_ramp_slope(2.9) == 0.10 and c.max_ramp_slope(4) == 0.08 and c.max_ramp_slope(7) == 0.06
    assert c.max_ramp_slope(10, accessible=False) == 0.12
    assert c.ramp_length(0.25) == pytest.approx(2.5)
    assert c.ramp_length(0.4) == pytest.approx(5.0)
    assert c.ramp_length(0.5) == pytest.approx(0.5 / 0.06)
    # La rampa obtenida siempre respeta la pendiente máxima de su propia longitud.
    for h in (0.05, 0.2, 0.29, 0.3, 0.45, 0.48, 0.6, 1.0):
        length = c.ramp_length(h)
        assert h / length <= c.max_ramp_slope(length) + 1e-12
