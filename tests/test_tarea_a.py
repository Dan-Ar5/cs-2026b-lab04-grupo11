"""Pruebas de la tarea A: contar solicitudes por estado."""
import importlib, os, sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
mod = importlib.import_module(os.environ.get("MODULO", "tareas.contar_estados"))
from recojos.dominio import EstadoSolicitud  # noqa: E402


def sol(estado):
    return SimpleNamespace(estado=estado)


def test_cuenta_cada_estado():
    lista = [sol(EstadoSolicitud.PENDIENTE), sol(EstadoSolicitud.PENDIENTE), sol(EstadoSolicitud.CANCELADA)]
    assert mod.contar_por_estado(lista) == {"PENDIENTE": 2, "CANCELADA": 1}


def test_lista_vacia():
    assert mod.contar_por_estado([]) == {}


def test_no_incluye_estados_sin_solicitudes():
    assert "ASIGNADA" not in mod.contar_por_estado([sol(EstadoSolicitud.PENDIENTE)])


def test_acepta_cualquier_iterable():
    assert mod.contar_por_estado(sol(EstadoSolicitud.PENDIENTE) for _ in range(3)) == {"PENDIENTE": 3}


def test_no_modifica_la_entrada():
    lista = [sol(EstadoSolicitud.ASIGNADA)]
    mod.contar_por_estado(lista)
    assert len(lista) == 1
