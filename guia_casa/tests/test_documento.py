"""Coherencia entre el LaTeX, la librería y el script."""
import re
from pathlib import Path

import pytest

import calculadoras
from casa import calculos as c

LATEX = Path(__file__).resolve().parents[1] / "latex"
MAIN = (LATEX / "main.tex").read_text(encoding="utf-8")
CHAPTERS = sorted((LATEX / "capitulos").glob("*.tex"))
ALL_TEX = MAIN + "".join(p.read_text(encoding="utf-8") for p in CHAPTERS)


def test_every_chapter_is_included():
    included = set(re.findall(r"\\input\{capitulos/([^}]+)\}", MAIN))
    assert included == {p.stem for p in CHAPTERS}


def test_functions_cited_in_latex_exist():
    names = {n.replace(r"\_", "_") for n in re.findall(r"\\py\{([A-Za-z0-9_\\]+)", ALL_TEX)}
    names -= {"casa", "True", "from"}
    missing = [n for n in names if not hasattr(c, n)]
    assert not missing, missing


def test_every_public_function_is_documented_in_appendix():
    appendix = (LATEX / "capitulos" / "B_formulas.tex").read_text(encoding="utf-8").replace(r"\_", "_")
    public = [n for n, v in vars(c).items() if callable(v) and not n.startswith("_")
              and getattr(v, "__module__", "") == c.__name__ and not isinstance(v, type)]
    missing = [n for n in public if n not in appendix]
    assert not missing, missing


def test_labels_are_unique_and_refs_resolve():
    labels = re.findall(r"\\label\{([^}]+)\}", ALL_TEX)
    assert len(labels) == len(set(labels))
    refs = set(re.findall(r"\\ref\{([^}]+)\}", ALL_TEX))
    assert refs <= set(labels), refs - set(labels)


def test_disclaimer_present():
    assert "No sustituye el consejo" in MAIN


@pytest.mark.parametrize("argv, expected", [
    (["pintura", "--perimetro", "16", "--altura", "2.5", "--huecos", "3.5"], "Botes de 4,0 L: 3"),
    (["suelo", "--superficie", "18.5", "--caja", "2.22"], "Cajas: 9"),
    (["azulejos", "--superficie", "6", "--ancho", "30", "--alto", "60"], "Piezas: 37"),
    (["rodapie", "--perimetro", "18", "--puertas", "0.8", "0.8"], "Tiras de 2,4 m: 8"),
    (["inglete", "--esquina", "135"], "22,5°"),
    (["cable", "--potencia", "3680", "--longitud", "25"], "Intensidad: 16,00 A"),
    (["rocio", "--temperatura", "20", "--humedad", "65", "--superficie", "12"], "Condensa"),
    (["frio", "--superficie", "20"], "2,00 kW"),
    (["aerotermia", "--demanda", "8000", "--scop", "3.5", "--precio-luz", "0.16", "--precio-gas", "0.09"],
     "Ahorro: 416,89"),
    (["gas", "--m3", "85"], "994,5 kWh"),
    (["mortero", "--litros", "100"], "2 sacos"),
    (["fianza", "--renta", "900"], "2.700,00"),
    (["solar", "--kwp", "4", "--precio-luz", "0.16", "--precio-excedente", "0.06", "--coste", "5000"],
     "Retorno simple: 9,5 años"),
    (["piscina", "--largo", "8", "--ancho", "4", "--prof-min", "1.2", "--prof-max", "1.8", "--bomba", "8",
      "--subir-cloro", "2", "--riqueza", "65"], "Producto: 148 g"),
    (["rampa", "--altura", "0.4"], "Longitud mínima: 5,00 m"),
])
def test_cli(argv, expected, capsys):
    lines = calculadoras.main(argv)
    assert any(expected in line for line in lines), lines
