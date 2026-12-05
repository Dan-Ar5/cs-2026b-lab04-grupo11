"""Borrador v1: el equipo solo quitó el paquete inexistente (puntos_helper); el resto sigue igual. NO se usa."""
import pickle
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
