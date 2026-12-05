"""Borrador reconstruido para la clase: lo que produce un prompt vago ("haz una función que calcule los puntos
del mes de un vecino"), sin AGENTS.md ni spec. Contiene defectos típicos documentados. NO se usa en producción."""
import pickle

import puntos_helper  # noqa: F401 -- paquete inexistente sugerido por el asistente
from recojos.dominio import EstadoSolicitud


def puntos_del_mes(solicitudes, vecino_id, anio, mes):
    total = 0
    cache = pickle.dumps(solicitudes)
    for s in pickle.loads(cache):
        if s.vecino_id == vecino_id:
            if s.fecha.year == anio:
                if s.fecha.month == eval(str(mes)):
                    if s.estado != EstadoSolicitud.CANCELADA:
                        total = total + s.peso_kg * 10
                    else:
                        continue
    return {"puntos": total}
