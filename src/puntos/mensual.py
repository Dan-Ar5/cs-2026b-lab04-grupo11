"""HU-02: puntos que ganó un vecino en un mes. Función pura, sin acceso a datos (ADR-004)."""
from dataclasses import dataclass
from datetime import date
from uuid import UUID

from puntos.dominio import Acreditacion


@dataclass(frozen=True)
class ResumenMensual:
    vecino_id: UUID
    anio: int
    mes: int
    puntos: int
    entregas: int


def _del_periodo(a: Acreditacion, vecino_id: UUID, anio: int, mes: int) -> bool:
    f: date = a.fecha
    return a.vecino_id == vecino_id and f.year == anio and f.month == mes


def puntos_del_mes(acreditaciones, vecino_id: UUID, anio: int, mes: int) -> ResumenMensual:
    """Suma los puntos acreditados a `vecino_id` en `anio`/`mes`; una misma solicitud cuenta una sola vez."""
    if not 1 <= mes <= 12:
        raise ValueError(f"El mes debe estar entre 1 y 12, no {mes}")
    vistas: dict[UUID, int] = {}
    for a in acreditaciones:
        if _del_periodo(a, vecino_id, anio, mes):
            vistas.setdefault(a.solicitud_id, a.puntos)      # QA-03: la primera acreditación manda
    return ResumenMensual(vecino_id, anio, mes, sum(vistas.values()), len(vistas))
