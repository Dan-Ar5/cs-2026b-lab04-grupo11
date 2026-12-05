"""Pruebas de la tarea B: validar el peso de un recojo."""
import importlib, os, sys
from decimal import Decimal
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
mod = importlib.import_module(os.environ.get("MODULO", "tareas.validar_peso"))


@pytest.mark.parametrize("valor,esperado", [(4.5, Decimal("4.5")), (1, Decimal("1")), ("3.5", Decimal("3.5")), (100, Decimal("100"))])
def test_pesos_validos(valor, esperado):
    assert mod.validar_peso(valor) == esperado


@pytest.mark.parametrize("valor", [0, -2, 100.01, 150])
def test_fuera_de_rango(valor):
    with pytest.raises(ValueError, match="peso"):
        mod.validar_peso(valor)


@pytest.mark.parametrize("valor", ["abc", None, "", float("nan"), float("inf")])
def test_valores_no_numericos(valor):
    with pytest.raises(ValueError, match="peso"):
        mod.validar_peso(valor)
