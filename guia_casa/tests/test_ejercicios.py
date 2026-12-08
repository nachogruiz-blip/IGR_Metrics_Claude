"""Apéndice D: ejercicios resueltos."""
import pytest

from casa import calculos as c


def test_d1_dormitorio():
    area = c.wall_area(13, 2.5, 1.6 + 1.44)
    assert area == pytest.approx(29.46)
    litres = c.paint_litres(area)
    assert litres == pytest.approx(6.48, abs=0.01) and c.cans_needed(litres, 4) == 2
    assert c.paint_litres(10.5) == pytest.approx(2.31)
    assert c.floor_boxes(10.5, 2.13) == 6
    assert c.skirting_pieces(13, (0.8,)) == 6


def test_d2_cocina():
    amps = c.current(2200 + 900 + 1500)
    assert amps == pytest.approx(20)
    assert amps > c.CIRCUITS["C5"].breaker_a


def test_d3_cargador():
    assert c.min_section(35, 32) == 10
    assert c.voltage_drop(35, 32, 10) == pytest.approx(4.67, abs=0.01)


def test_d4_moho():
    assert c.dew_point(19, 0.70) == pytest.approx(13.4, abs=0.05)
    assert c.condensation_risk(12, 19, 0.70)
    assert c.dew_point(19, 0.55) == pytest.approx(9.75, abs=0.05)
    assert not c.condensation_risk(12, 19, 0.55)


def test_d5_aerotermia():
    r = c.heating_cost_comparison(9000, 3.6, 0.18, 0.9, 0.10)
    assert (r["aerotermia"], r["caldera"], r["ahorro"]) == pytest.approx((450, 1000, 550))
    assert c.heat_pump_electricity(9000, 3.6) == pytest.approx(2500)


def test_d6_placas():
    prod = c.pv_annual_yield(3, 5)
    assert prod == pytest.approx(4380) and c.panels_needed(3000) == 7
    r = c.pv_savings(prod, 0.45, 0.16, 0.05)
    assert r["ahorro_autoconsumo"] == pytest.approx(315.36)
    assert r["compensacion"] == pytest.approx(120.45)
    assert r["ahorro_total"] == pytest.approx(435.81)
    assert c.simple_payback(3 * 1300, r["ahorro_total"]) == pytest.approx(8.9, abs=0.05)


def test_d7_rampa():
    assert c.ramp_length(0.34) == pytest.approx(4.25)


def test_d8_piscina():
    v = c.pool_volume(10, 5, 1, 2)
    assert v == pytest.approx(75)
    assert c.filtration_hours(v, 10) == pytest.approx(7.5)
    assert c.pool_dose_grams(v, 1, 0.70) == pytest.approx(107, abs=0.5)
