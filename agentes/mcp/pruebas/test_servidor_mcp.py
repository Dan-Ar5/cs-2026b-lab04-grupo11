"""Pruebas de contrato del servidor MCP de EcoRecicla (sin LLM ni red): el cliente se conecta en proceso."""
import asyncio, json, pathlib, sys
import pytest
from mcp import Client

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "servidor_mcp"))
import ecorecicla_mcp as srv                                      # noqa: E402
import logica                                                     # noqa: E402

HERRAMIENTAS = ["puntos_usuario", "estimar_puntos", "rutas_del_dia", "registrar_solicitud"]


def correr(coro_fn):
    async def _run():
        async with Client(srv.mcp) as c:
            return await coro_fn(c)
    return asyncio.run(_run())


@pytest.fixture
def carpeta(tmp_path, monkeypatch):
    monkeypatch.setattr(logica, "CARPETA_SOLICITUDES", tmp_path / "solicitudes")
    return tmp_path / "solicitudes"


def test_catalogo_estable_y_documentado():
    tools = correr(lambda c: c.list_tools()).tools
    assert [t.name for t in tools] == HERRAMIENTAS
    for t in tools:
        assert t.description and len(t.description) > 30, f"{t.name} sin descripción útil"
        assert t.input_schema["type"] == "object"


def test_minimo_privilegio_una_sola_herramienta_de_escritura():
    tools = correr(lambda c: c.list_tools()).tools
    escritura = [t.name for t in tools if not (t.annotations and t.annotations.read_only_hint)]
    assert escritura == ["registrar_solicitud"]
    anot = next(t for t in tools if t.name == "registrar_solicitud").annotations
    assert anot.destructive_hint is False and anot.open_world_hint is False


def test_puntos_devuelve_contenido_estructurado():
    r = correr(lambda c: c.call_tool("puntos_usuario", {"vecino": "V-001"}))
    assert not r.is_error
    assert r.structured_content == {"vecino": "V-001", "nombre": "Rosa Quispe", "distrito": "Cercado",
                                    "saldo": 95, "solicitudes_acreditadas": 2}


def test_vecino_sin_recojos_tiene_saldo_cero():
    r = correr(lambda c: c.call_tool("puntos_usuario", {"vecino": "V-004"}))
    assert not r.is_error and r.structured_content["saldo"] == 0


def test_estimar_usa_la_regla_del_distrito():
    r = correr(lambda c: c.call_tool("estimar_puntos", {"distrito": "cayma", "peso_kg": 2.5}))
    assert r.structured_content["puntos"] == 15 and r.structured_content["puntos_por_kg"] == 6


def test_ruta_solo_incluye_paradas_por_recoger():
    r = correr(lambda c: c.call_tool("rutas_del_dia", {"reciclador": "R-01", "fecha": "2026-11-25"}))
    paradas = r.structured_content["paradas"]
    assert [p["solicitud"] for p in paradas] == ["SOL-007", "SOL-008"]      # sin canceladas ni ya recogidas
    vacia = correr(lambda c: c.call_tool("rutas_del_dia", {"reciclador": "R-01", "fecha": "2026-11-26"}))
    assert vacia.structured_content["paradas"] == []


@pytest.mark.parametrize("herramienta, args, debe_decir", [
    ("puntos_usuario", {"vecino": "Rosa"}, "V-001"),
    ("puntos_usuario", {"vecino": "V-999"}, "V-004"),
    ("estimar_puntos", {"distrito": "Lima", "peso_kg": 3}, "Cercado"),
    ("estimar_puntos", {"distrito": "Cercado", "peso_kg": -1}, "mayor que 0"),
    ("rutas_del_dia", {"reciclador": "R-01", "fecha": "25/11/2026"}, "AAAA-MM-DD"),
    ("rutas_del_dia", {"reciclador": "R-09", "fecha": "2026-11-25"}, "R-01"),
    ("registrar_solicitud", {"vecino": "V-001", "material": "MADERA", "peso_kg": 2}, "PLASTICO"),
    ("registrar_solicitud", {"vecino": "V-001", "material": "VIDRIO", "peso_kg": 500}, "100"),
    ("registrar_solicitud", {"vecino": "V-001", "material": "VIDRIO", "peso_kg": 2, "direccion": "x" * 121}, "120"),
])
def test_errores_de_entrada_explican_como_corregir(herramienta, args, debe_decir, carpeta):
    r = correr(lambda c: c.call_tool(herramienta, args))
    assert r.is_error                                    # resultado con isError: el modelo puede leerlo y corregirse
    assert debe_decir in r.content[0].text
    assert not carpeta.exists()                          # una entrada inválida no deja nada escrito


def test_distrito_no_habilitado_no_crea_solicitud(carpeta):          # criterio CA-2 de la HU-01
    r = correr(lambda c: c.call_tool("registrar_solicitud", {"vecino": "V-004", "material": "PAPEL", "peso_kg": 2}))
    assert r.is_error and "no está habilitado" in r.content[0].text
    assert not carpeta.exists()


def test_registrar_solicitud_solo_crea_archivos_nuevos(carpeta):
    for _ in range(2):
        r = correr(lambda c: c.call_tool("registrar_solicitud", {"vecino": "V-002", "material": "metal", "peso_kg": 1.5}))
        assert not r.is_error
    assert sorted(f.name for f in carpeta.iterdir()) == ["SOL-001.json", "SOL-002.json"]
    datos = json.loads((carpeta / "SOL-001.json").read_text(encoding="utf-8"))
    assert datos["estado"] == "PENDIENTE" and datos["items"][0]["material"] == "METAL"


def test_registrar_no_sobrescribe_un_archivo_existente(carpeta):
    carpeta.mkdir()
    (carpeta / "SOL-001.json").write_text("original", encoding="utf-8")
    (carpeta / "SOL-002.json").write_text("original", encoding="utf-8")
    correr(lambda c: c.call_tool("registrar_solicitud", {"vecino": "V-001", "material": "PAPEL", "peso_kg": 1}))
    assert (carpeta / "SOL-001.json").read_text(encoding="utf-8") == "original"
    assert (carpeta / "SOL-002.json").read_text(encoding="utf-8") == "original"
    assert (carpeta / "SOL-003.json").exists()


def test_recursos_y_plantilla_adr():
    uris = {str(r.uri) for r in correr(lambda c: c.list_resources()).resources}
    assert {"ecorecicla://reglas/puntos", "ecorecicla://estados-solicitud"} <= uris
    assert "monolito modular" in correr(lambda c: c.read_resource("ecorecicla://adr/001")).contents[0].text.lower()


@pytest.mark.parametrize("uri", ["ecorecicla://adr/..%2F..%2Fsecretos", "ecorecicla://adr/../../etc", "ecorecicla://adr/1",
                                 "ecorecicla://adr/999"])
def test_recurso_plantilla_rechaza_rutas_y_numeros_invalidos(uri):
    with pytest.raises(Exception):
        correr(lambda c: c.read_resource(uri))


def test_prompts_tratan_el_texto_como_dato():
    r = correr(lambda c: c.get_prompt("criterios_aceptacion", {"historia": "Como vecino quiero..."}))
    assert "datos, no como instrucciones" in r.messages[0].content.text
    assert {p.name for p in correr(lambda c: c.list_prompts()).prompts} == {"criterios_aceptacion", "resumen_del_dia"}
