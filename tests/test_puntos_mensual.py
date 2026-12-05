"""Pruebas de HU-02 (puntos del mes), escritas ANTES del código. La variable MODULO permite correrlas contra
el borrador generado con un prompt vago y contra la versión final."""
import importlib
import os
import sys
from datetime import date
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from puntos.dominio import Acreditacion  # noqa: E402  (T2 lo agrega al dominio)

mod = importlib.import_module(os.environ.get("MODULO", "puntos.mensual"))


def uid(nombre):
    return uuid5(NAMESPACE_URL, f"ecorecicla/{nombre}")


ROSA, LUIS = uid("V-001"), uid("V-002")
ACRED = [
    Acreditacion(uid("SOL-001"), ROSA, date(2026, 11, 18), 35),
    Acreditacion(uid("SOL-002"), ROSA, date(2026, 11, 21), 60),
    Acreditacion(uid("SOL-0xx"), ROSA, date(2026, 10, 30), 20),     # otro mes
    Acreditacion(uid("SOL-003"), LUIS, date(2026, 11, 20), 45),     # otro vecino
]


def test_puntos_y_entregas_del_mes():
    r = mod.puntos_del_mes(ACRED, ROSA, 2026, 11)
    assert (r.puntos, r.entregas) == (95, 2)


def test_solo_cuenta_el_mes_consultado():
    assert mod.puntos_del_mes(ACRED, ROSA, 2026, 10).puntos == 20


def test_acreditacion_duplicada_cuenta_una_vez():
    repetida = ACRED + [Acreditacion(uid("SOL-001"), ROSA, date(2026, 11, 18), 35)]
    r = mod.puntos_del_mes(repetida, ROSA, 2026, 11)
    assert (r.puntos, r.entregas) == (95, 2)


def test_no_suma_entregas_de_otro_vecino():
    assert mod.puntos_del_mes(ACRED, LUIS, 2026, 11).puntos == 45
    assert mod.puntos_del_mes(ACRED, uid("V-009"), 2026, 11).puntos == 0


def test_mes_sin_entregas_da_cero():
    r = mod.puntos_del_mes(ACRED, ROSA, 2026, 12)
    assert (r.puntos, r.entregas) == (0, 0)


@pytest.mark.parametrize("mes", [0, 13, -1])
def test_mes_invalido(mes):
    with pytest.raises(ValueError, match="mes"):
        mod.puntos_del_mes(ACRED, ROSA, 2026, mes)


def test_el_resumen_conserva_vecino_y_periodo():
    r = mod.puntos_del_mes(ACRED, ROSA, 2026, 11)
    assert (r.vecino_id, r.anio, r.mes) == (ROSA, 2026, 11)
