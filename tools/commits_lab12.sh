#!/usr/bin/env bash
# Crea los commits del Lab 12 y la etiqueta v1.2-ia. Ejecutar en la raíz del clon, con el zip copiado encima.
set -e
git checkout -b lab12-ia 2>/dev/null || git checkout lab12-ia
printf '\n.coverage\ntrazas/.cov.json\n__pycache__/\n*.pyc\n.pytest_cache/\n' >> .gitignore
git add .gitignore
c() { git add "${@:2}"; git commit -q -m "$1"; }
c "E1: AGENTS.md, CLAUDE.md y prompt reutilizable"  AGENTS.md CLAUDE.md pyproject.toml .claude/commands .github/prompts
c "E2: especificación de HU-02 (spec, plan, tareas)" specs
c "E3: borradores del prompt vago y sus defectos"    borrador_ia
c "E4: pruebas de HU-02 primero (en rojo)"           tests/test_puntos_mensual.py
c "E5: Acreditacion y puntos_del_mes (en verde)"     src/puntos
c "E6: compuertas de calidad y CI"                   calidad/verificar.py calidad/dependencias_aprobadas.txt .github/workflows/calidad.yml trazas
c "E7: revisión de PR y experimento"                 calidad/revision_pr.md docs/lab12/experimento.csv docs/lab12/experimento.md docs/lab12/revision-pr.md docs/lab12/sesion-ia.md tareas tests/test_tarea_a.py tests/test_tarea_b.py
cat README_lab12.md >> README.md && rm README_lab12.md
c "E8: ADR-012, README y entrega"                    docs/architecture/adr/012-uso-de-ia-en-desarrollo.md docs/lab12 README.md tools/commits_lab12.sh
git add docs/lab12 calidad trazas src/puntos tests/test_puntos_mensual.py && { git diff --cached --quiet || git commit -q -m "Lab 12: archivos restantes"; }
git tag v1.2-ia
echo "Listo. Suba con: git push origin lab12-ia --tags"
