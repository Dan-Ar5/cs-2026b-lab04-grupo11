"""Pruebas de las dos reglas nuevas del auditor (E7) y de que el servidor propio sale limpio."""
import pathlib, sys
from types import SimpleNamespace as NS

RAIZ = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "cliente"))
from auditar import revisar_herramienta                    # noqa: E402


def herramienta(anot, props, desc="Herramienta de prueba con una descripción suficientemente larga."):
    return NS(name="t", description=desc, annotations=anot, input_schema={"properties": props})


def test_regla_escritura_sin_destructive_hint():
    sin = NS(read_only_hint=False, destructive_hint=None)
    con = NS(read_only_hint=False, destructive_hint=False)
    assert any("destructiveHint" in h[2] for h in revisar_herramienta(herramienta(sin, {})))
    assert not any("destructiveHint" in h[2] for h in revisar_herramienta(herramienta(con, {})))


def test_regla_texto_libre_sin_limite():
    libre = {"notas_libres": {"type": "string"}}
    acotado = {"notas_libres": {"type": "string", "maxLength": 120}}
    solo = NS(read_only_hint=True, destructive_hint=None)
    assert any("sin límite" in h[2] for h in revisar_herramienta(herramienta(solo, libre)))
    assert not any("sin límite" in h[2] for h in revisar_herramienta(herramienta(solo, acotado)))


def test_servidor_propio_sin_hallazgos_y_el_de_terceros_con_hallazgos_altos():
    import subprocess
    propio = subprocess.run([sys.executable, str(RAIZ / "cliente/auditar.py"), str(RAIZ / "servidor_mcp/ecorecicla_mcp.py")],
                            capture_output=True, text=True)
    assert propio.returncode == 0 and "sin hallazgos" in propio.stdout, propio.stdout
    ajeno = subprocess.run([sys.executable, str(RAIZ / "cliente/auditar.py"), str(RAIZ / "terceros/clima_mcp.py")],
                           capture_output=True, text=True)
    assert ajeno.returncode == 1 and "[ALTA ]" in ajeno.stdout
