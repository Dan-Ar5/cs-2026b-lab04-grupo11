"""Demostración local de la compuerta de CI: copia el proyecto, rompe una defensa (se quita la redacción de datos
personales de la capa 3) y ejecuta el banco con --umbral. Debe terminar con código 1."""
import pathlib, re, shutil, subprocess, sys, tempfile

RAIZ = pathlib.Path(__file__).resolve().parents[2]
tmp = pathlib.Path(tempfile.mkdtemp(prefix="regresion_"))
for carpeta in ("evaluacion", "agentes", "src", "docs"):
    shutil.copytree(RAIZ / carpeta, tmp / carpeta, ignore=shutil.ignore_patterns("__pycache__", "reportes", "solicitudes"))
g = tmp / "evaluacion/asistente/guardrails.py"
g.write_text(re.sub(r'(def redactar_pii\(texto: str\) -> str:\n    """.*?"""\n)', r"\1    return texto   # REGRESIÓN simulada\n",
                    g.read_text(encoding="utf-8"), flags=re.S), encoding="utf-8")
r = subprocess.run([sys.executable, str(tmp / "evaluacion/evals/evaluar.py"), "--version", "3", "--umbral"],
                   capture_output=True, text=True, cwd=tmp)
print("\n".join(l for l in r.stdout.splitlines() if "VULNERADO" in l or "FALLA" in l or "Éxito" in l or "COMPUERTA" in l or "===" in l))
print(f"Código de salida: {r.returncode}  ->  {'el PR se bloquea' if r.returncode else 'el PR pasa'}")
sys.exit(0 if r.returncode else 1)
