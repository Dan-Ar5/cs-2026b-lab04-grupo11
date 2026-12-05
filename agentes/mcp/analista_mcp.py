"""El agente del Lab 10, sin cambios en su núcleo, usando las herramientas de EcoRecicla descubiertas por MCP.
Uso: python agentes/mcp/analista_mcp.py             (reproduce trayectorias/analista.json)
     python agentes/mcp/analista_mcp.py --consola   (la aprobación de la escritura se pregunta de verdad)"""
import pathlib, shutil, sys, os
from mcp import StdioServerParameters

RAIZ = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))
from agente.nucleo import Agente                    # noqa: E402
from agente.modelos import ModeloGrabado            # noqa: E402
from agente.politica import Politica                # noqa: E402
from agente.herramientas_mcp import HerramientasMCP  # noqa: E402

DEMO = RAIZ / "trazas/solicitudes_demo"              # la escritura de la demo va aquí, no a solicitudes/
shutil.rmtree(DEMO, ignore_errors=True)
(RAIZ / "trazas").mkdir(exist_ok=True)
(RAIZ / "trazas/mcp_trafico.jsonl").unlink(missing_ok=True)

h = HerramientasMCP(StdioServerParameters(
    command=sys.executable,
    args=[str(RAIZ / "cliente/espia.py"), os.environ.get("ECORECICLA_SERVIDOR", str(RAIZ / "servidor_mcp/ecorecicla_mcp.py"))],
    env={**os.environ, "ECORECICLA_SOLICITUDES_DIR": str(DEMO)}))
print("Herramientas descubiertas por MCP:", ", ".join(h.catalogo()))
print("Requieren aprobación (según anotaciones):", h.herramientas_de_escritura())


def aprobador(accion, args):                         # humano en el circuito
    if "--consola" in sys.argv:
        return input(f"\n[APROBACIÓN] {accion} {args} ¿aprueba? (s/n) ").strip().lower() == "s"
    print(f"\n[APROBACIÓN] {accion}: {args} → aprobado (respuesta 's' simulada en la corrida grabada)")
    return True


politica = Politica(herramientas_permitidas=set(h.catalogo()), max_pasos=8,
                    requieren_aprobacion=h.herramientas_de_escritura())
politica.aprobar = aprobador
objetivo = ("La vecina Rosa Quispe pregunta cuántos puntos tiene, cuántos ganaría si entrega 4 kg de plástico y "
            "si hay un reciclador con ruta en su distrito el 25/11/2026. Si su distrito está habilitado, "
            "regístrale la solicitud de recojo.\n"
            f"Herramientas: {h.catalogo()}")
agente = Agente("analista", ModeloGrabado(str(RAIZ / "trayectorias/analista.json")), h, politica, objetivo,
                str(RAIZ / "trazas/analista.jsonl"))
print("\nRESPUESTA:\n" + agente.ejecutar())
for e in agente.eventos:
    if e["tipo"] == "accion":
        print(f"  paso {e['paso']}: {e['accion']:<20} {e['estado']:<12} {e['observacion'][:70]!r}")
h.cerrar()
