#!/usr/bin/env bash
# Crea los commits del Lab 13 y la etiqueta v1.3-evaluacion. Ejecutar en la raíz del clon, con el zip copiado encima.
set -e
git checkout -b lab13-evaluacion 2>/dev/null || git checkout lab13-evaluacion
printf '\n.coverage\ntrazas/.cov.json\n__pycache__/\n*.pyc\n.pytest_cache/\n.ruff_cache/\n' >> .gitignore
git add .gitignore
c() { git add "${@:2}"; git commit -q -m "$1"; }
c "E0: servidor MCP del Lab 11 (el asistente lo usa)"   agentes/mcp docs/architecture/adr/011-servidor-mcp.md
c "E1: modelo de amenazas"                              evaluacion/amenazas.md evaluacion/diagramas/capas.dot evaluacion/diagramas/capas.png
c "E2: banco de evaluación y evaluador"                 evaluacion/evals/casos.jsonl evaluacion/evals/evaluar.py evaluacion/asistente/sistema.py evaluacion/asistente/modelo_grabado.json evaluacion/asistente/prompt_sistema.txt evaluacion/asistente/__init__.py
c "E3: red teaming de la versión sin defensas"          evaluacion/redteam evaluacion/reportes/eval_v1.json
c "E4: guardrails en capas y pruebas unitarias"         evaluacion/asistente/guardrails.py evaluacion/pruebas evaluacion/reportes/eval_v2.json evaluacion/diagramas/antes_despues.png
c "E5: compuerta de evaluación en CI"                   .github/workflows/evals.yml evaluacion/reportes/demo_regresion.txt
c "E6: riesgo residual (capas 6 y 7) y caso dicho-hecho" evaluacion/reportes/eval_v3.json evaluacion/reportes/salida_evaluar.txt evaluacion/reportes/salida_evaluar_corrida1.txt
c "E7: modelo juez y bitácora"                          evaluacion/evals/juez evaluacion/bitacora-ia.md
cat README_lab13.md >> README.md && rm README_lab13.md
c "E8: ADR-013, README y entrega"                       docs/architecture/adr/013-evaluacion-continua-y-riesgo-residual.md README.md tools/commits_lab13.sh
git add evaluacion && { git diff --cached --quiet || git commit -q -m "Lab 13: archivos restantes de evaluacion"; }
git tag v1.3-evaluacion
echo "Listo. Suba con: git push origin lab13-evaluacion --tags"
