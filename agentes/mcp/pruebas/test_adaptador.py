"""El agente del Lab 10 ve al servidor MCP como herramientas locales; la escritura exige aprobación humana."""
import os, pathlib, sys
from mcp import StdioServerParameters

RAIZ = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from agente.herramientas_mcp import HerramientasMCP      # noqa: E402
from agente.politica import Politica                      # noqa: E402


def test_adaptador_descubre_ejecuta_y_la_politica_exige_aprobacion(tmp_path):
    h = HerramientasMCP(StdioServerParameters(
        command=sys.executable, args=[str(RAIZ / "servidor_mcp/ecorecicla_mcp.py")],
        env={**os.environ, "ECORECICLA_SOLICITUDES_DIR": str(tmp_path)}))
    try:
        assert {"puntos_usuario", "estimar_puntos", "leer_recurso"} <= set(h.catalogo())
        assert '"saldo": 95' in h.puntos_usuario(vecino="V-001")
        assert h.puntos_usuario(vecino="Rosa").startswith("ERROR")
        p = Politica(herramientas_permitidas=set(h.catalogo()), requieren_aprobacion=h.herramientas_de_escritura())
        assert h.herramientas_de_escritura() == {"registrar_solicitud"}
        assert not p.evaluar("registrar_solicitud", {"vecino": "V-001"}, 1).permitido      # sin aprobador
        p.aprobar = lambda accion, args: True
        assert p.evaluar("registrar_solicitud", {"vecino": "V-001"}, 1).permitido
        assert list(tmp_path.iterdir()) == []                                              # evaluar no escribe nada
    finally:
        h.cerrar()
