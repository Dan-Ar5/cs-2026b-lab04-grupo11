"""Línea base del catálogo (E6): primer borrador con 6 herramientas y descripciones largas.
Se conserva SOLO para medir el costo de contexto antes de optimizar; no se conecta a ningún host.
Reutiliza la misma lógica (logica.py) que el servidor final."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "servidor_mcp"))

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
import datos_demo as D
import logica as L
from ecorecicla_mcp import Corto, PuntosVecino, Estimacion, RutaDia   # mismos tipos de salida y límites que el final

SL = ToolAnnotations(read_only_hint=True, open_world_hint=False)
mcp = MCPServer("ecorecicla-v1")


def _o(f, *a):
    try:
        return f(*a)
    except L.EntradaInvalida as e:
        raise ToolError(str(e))


@mcp.tool(title="Puntos de un vecino", annotations=SL)
def puntos_usuario(vecino: Corto(10)) -> PuntosVecino:
    """Consulta el saldo de puntos acumulados por un vecino de EcoRecicla AQP a partir de los recojos que ya fueron
    pesados y acreditados. Recibe el código del vecino, que siempre tiene el formato V-001, V-002, etc. (letra V,
    guion y tres dígitos). Devuelve el nombre, el distrito, el saldo actual y la cantidad de solicitudes acreditadas.
    No modifica ningún dato. Si el código no existe, devuelve un error con los códigos válidos."""
    return _o(L.puntos_de, vecino)


@mcp.tool(title="Regla de puntos de un distrito", annotations=SL)
def regla_de_puntos(distrito: Corto(20)) -> dict:
    """Devuelve cuántos puntos por kilogramo otorga la municipalidad en el distrito indicado (Cercado, Yanahuara o
    Cayma). Si el distrito no tiene una regla propia se aplica la regla base de 5 puntos por kilogramo. No modifica
    ningún dato y no necesita otros parámetros."""
    r = D.REGLAS.get(distrito.strip().title())
    return {"distrito": distrito, "puntos_por_kg": r.puntos_por_kg if r else D.PUNTOS_BASE_POR_KG}


@mcp.tool(title="Estimar puntos de un recojo", annotations=SL)
def estimar_puntos(distrito: Corto(20), peso_kg: float) -> Estimacion:
    """Calcula cuántos puntos ganaría un vecino si entrega un recojo de un peso determinado en un distrito. El
    distrito debe ser uno de los distritos de Arequipa configurados por la municipalidad y el peso debe estar
    expresado en kilogramos, ser mayor que cero y no superar los 100 kg. Usa la regla vigente del distrito. Devuelve
    el distrito, el peso, los puntos por kilogramo y el total de puntos. No modifica ningún dato."""
    return _o(L.estimar, distrito, peso_kg)


@mcp.tool(title="Ruta del día de un reciclador", annotations=SL)
def rutas_del_dia(reciclador: Corto(10), fecha: Corto(10)) -> RutaDia:
    """Devuelve la lista ordenada de paradas que un reciclador todavía debe visitar en una fecha dada. Recibe el
    código del reciclador (R-01, R-02) y la fecha con formato AAAA-MM-DD. Solo incluye solicitudes en estado ASIGNADA;
    las solicitudes canceladas, recogidas, pesadas o con puntos acreditados no aparecen. Cada parada indica el orden,
    la solicitud, la dirección, los materiales y el peso estimado. No modifica ningún dato."""
    return _o(L.ruta_de, reciclador, fecha)


@mcp.tool(title="Solicitudes por estado", annotations=SL)
def solicitudes_por_estado(estado: Corto(20), distrito: Corto(20) = "") -> list[dict]:
    """Lista las solicitudes de recojo que se encuentran en un estado (PENDIENTE, ASIGNADA, RECOGIDA, PESADA,
    PUNTOS_ACREDITADOS o CANCELADA), opcionalmente filtradas por distrito. Devuelve como máximo 20 solicitudes con su
    número, vecino, distrito y estado. No modifica ningún dato."""
    return [{"solicitud": n, "distrito": next(k for k, d in D.DISTRITOS.items() if d.id == s.distrito_id),
             "estado": s.estado.value} for n, s in D.SOLICITUDES.items()
            if s.estado.value == estado.upper() and distrito.lower() in
            next(k for k, d in D.DISTRITOS.items() if d.id == s.distrito_id).lower()][:20]


@mcp.tool(title="Registrar solicitud de recojo",
          annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False,
                                      open_world_hint=False))
def registrar_solicitud(vecino: Corto(10), material: Corto(10), peso_kg: float, direccion: Corto(120) = "") -> str:
    """Registra una nueva solicitud de recojo de reciclables para un vecino. Crea un archivo nuevo con el nombre
    SOL-NNN.json en la carpeta de solicitudes y nunca modifica ni borra archivos existentes. Recibe el código del
    vecino (V-001), el material (PAPEL, CARTON, PLASTICO, VIDRIO o METAL), el peso estimado en kilogramos (mayor que
    0 y hasta 100) y, opcionalmente, la dirección de recojo (hasta 120 caracteres; si se omite se usa la del vecino).
    El distrito del vecino debe estar habilitado por la municipalidad; si no lo está, devuelve un error."""
    return _o(L.registrar, vecino, material, peso_kg, direccion)


if __name__ == "__main__":
    mcp.run()
