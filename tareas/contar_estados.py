"""Tarea A: contar solicitudes por estado."""
from collections import Counter


def contar_por_estado(solicitudes):
    """Devuelve {nombre_del_estado: cantidad} solo con los estados presentes.

    Acepta cualquier iterable de objetos con atributo ``estado`` (EstadoSolicitud)
    y no modifica la entrada.
    """
    return dict(Counter(s.estado.name for s in solicitudes))
