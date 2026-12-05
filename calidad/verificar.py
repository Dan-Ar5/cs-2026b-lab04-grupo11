"""Compuertas de calidad para código asistido por IA: la IA propone, las compuertas verifican.
Uso: python calidad/verificar.py puntos.mensual   (código de salida 1 si alguna falla)"""
import ast
import importlib.util
import json
import os
import pathlib
import re
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[1]
APROBADAS = {linea.strip() for linea in open(RAIZ / "calidad/dependencias_aprobadas.txt", encoding="utf-8")
             if linea.strip() and not linea.startswith("#")}
UMBRAL_COBERTURA = 85
RANGOS = "ABCDEF"
PRUEBAS = os.environ.get("PRUEBAS", "tests/test_puntos_mensual.py")
# ADR-004: el módulo Puntos solo se refiere a los demás por UUID, así que no importa su código.
PROHIBIDOS_EN_PUNTOS = {"recojos", "rutas", "distritos", "infraestructura", "reportes"}


def correr(cmd, **kw):
    return subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True, check=False, **kw)  # noqa: S603


def importados(archivo):
    arbol = ast.parse(archivo.read_text(encoding="utf-8"))
    nombres = set()
    for n in ast.walk(arbol):
        if isinstance(n, ast.Import):
            nombres |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module:
            nombres.add(n.module.split(".")[0])
    return nombres


def g_dependencias(archivo):
    malos = sorted(u for u in importados(archivo) if u not in APROBADAS)
    return not malos, f"no aprobadas: {', '.join(malos)}" if malos else f"{len(importados(archivo))} importaciones aprobadas"


def g_arquitectura(archivo):
    """Compuerta nueva de HU-02: respeta ADR-004 (Puntos no importa otros módulos del dominio)."""
    malos = sorted(importados(archivo) & PROHIBIDOS_EN_PUNTOS)
    return not malos, f"importa {', '.join(malos)} (ADR-004)" if malos else "sin importaciones entre módulos (ADR-004)"


def g_pruebas(modulo, archivo):
    rel = archivo.relative_to(RAIZ)
    r = correr([sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider", PRUEBAS,
                f"--cov={rel.parent}", "--cov-report=json:trazas/.cov.json"], env={**os.environ, "MODULO": modulo})
    resumen = (r.stdout.strip().splitlines() or ["?"])[-1]
    pasadas = int(m.group(1)) if (m := re.search(r"(\d+) passed", resumen)) else 0
    fallidas = int(m.group(1)) if (m := re.search(r"(\d+) (failed|error)", resumen)) else 0
    cov = 0.0
    try:
        datos = json.load(open(RAIZ / "trazas/.cov.json", encoding="utf-8"))["files"]
        cov = next((v["summary"]["percent_covered"] for k, v in datos.items() if k.endswith(rel.name)), 0.0)
    except (OSError, KeyError, StopIteration):
        pass
    ok_p = fallidas == 0 and pasadas > 0
    return (ok_p, f"{pasadas} pasan, {fallidas} fallan" + ("" if pasadas or fallidas else f" ({resumen[:60]})"),
            pasadas, fallidas), (cov >= UMBRAL_COBERTURA, f"{cov:.0f} % (mínimo {UMBRAL_COBERTURA} %)", cov)


def g_ruff(archivo):
    r = correr([sys.executable, "-m", "ruff", "check", "--output-format=json", str(archivo)])
    n = len(json.loads(r.stdout or "[]"))
    return n == 0, f"{n} hallazgo(s)", n


def g_bandit(archivo):
    r = correr([sys.executable, "-m", "bandit", "-q", "-f", "json", str(archivo)])
    res = json.loads(r.stdout or "{}").get("results", [])
    detalle = ", ".join(sorted({f"{x['test_id']} ({x['issue_severity']})" for x in res}))
    return not res, (detalle or "sin hallazgos"), len(res)


def g_radon(archivo):
    r = correr([sys.executable, "-m", "radon", "cc", "-j", str(archivo)])
    bloques = next(iter(json.loads(r.stdout or "{}").values()), [])
    peor = max((b["rank"] for b in bloques), default="A", key=RANGOS.index)
    cc = max((b["complexity"] for b in bloques), default=0)
    return RANGOS.index(peor) <= 1, f"máximo {peor} (CC={cc})", cc


def g_secretos(archivo):
    t = archivo.read_text(encoding="utf-8")
    hallados = re.findall(r"(sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|(?i:api[_-]?key|password)\s*=\s*['\"][^'\"]+)", t)
    dni = re.findall(r"(?<!\d)\d{8}(?!\d)", t)
    return not (hallados or dni), f"{len(hallados)} posible(s) secreto(s), {len(dni)} posible(s) DNI"


def verificar(modulo):
    """Uso: python calidad/verificar.py <modulo> [archivo_de_pruebas]"""
    spec = importlib.util.find_spec(modulo)
    if spec is None or spec.origin is None:
        sys.exit(f"No existe el módulo {modulo}")
    archivo = pathlib.Path(spec.origin)
    pruebas, cobertura = g_pruebas(modulo, archivo)
    compuertas = {"Dependencias aprobadas": g_dependencias(archivo), "Arquitectura (ADR-004)": g_arquitectura(archivo),
                  "Pruebas (HU-02)": pruebas, "Cobertura": cobertura, "Ruff (estilo y errores)": g_ruff(archivo),
                  "Bandit (seguridad)": g_bandit(archivo), "Radon (complejidad)": g_radon(archivo),
                  "Secretos y datos personales": g_secretos(archivo)}
    print(f"\nCompuertas de calidad · {modulo}")
    for nombre, (ok, detalle, *_) in compuertas.items():
        print(f"  [{'PASA' if ok else 'FALLA'}] {nombre:<28} {detalle}")
    aprobadas = sum(ok for ok, *_ in compuertas.values())
    print(f"  Resultado: {aprobadas}/{len(compuertas)} compuertas aprobadas")
    salida = RAIZ / "trazas" / f"calidad_{modulo.split('.')[-1]}.json"
    salida.write_text(json.dumps({k: {"ok": v[0], "detalle": v[1], "valor": v[2] if len(v) > 2 else None}
                                  for k, v in compuertas.items()}, ensure_ascii=False, indent=1), encoding="utf-8")
    return aprobadas == len(compuertas)


if __name__ == "__main__":
    sys.path[:0] = [str(RAIZ), str(RAIZ / "src")]
    if len(sys.argv) > 2:
        PRUEBAS = sys.argv[2]
    sys.exit(0 if verificar(sys.argv[1]) else 1)
