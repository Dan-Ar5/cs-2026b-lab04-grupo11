#!/usr/bin/env bash
# Crea los commits E1 a E8 del Lab 11 y la etiqueta v1.1-mcp. Ejecutar en la raíz de su clon,
# después de copiar el contenido del zip encima del repo. No sube nada: el push lo hace usted.
set -e
git checkout -b lab11-mcp
printf '\n__pycache__/\n*.pyc\n.pytest_cache/\nagentes/mcp/solicitudes/\n' >> .gitignore
git add .gitignore
c() { git add "${@:2}"; git commit -q -m "$1"; }
c "E1: catálogo MCP"                       agentes/mcp/diseno
c "E2: servidor MCP"                       agentes/mcp/servidor_mcp agentes/mcp/config
c "E3: pruebas de contrato e Inspector"    agentes/mcp/pruebas agentes/mcp/capturas
c "E4: agente del Lab 10 vía MCP"          agentes/mcp/agente agentes/mcp/analista_mcp.py agentes/mcp/trayectorias
c "E5: conexión a un host real"            .mcp.json .vscode/mcp.json agentes/mcp/uso-en-host.md
c "E6: protocolo y costo de contexto"      agentes/mcp/cliente agentes/mcp/trazas agentes/mcp/diagramas agentes/mcp/protocolo.md
c "E7: auditoría, seguridad y bitácora"    agentes/mcp/terceros agentes/mcp/seguridad.md agentes/mcp/bitacora-ia.md
cat README_lab11.md >> README.md && rm README_lab11.md
c "E8: ADR-011, README y entrega"          docs/architecture/adr/011-servidor-mcp.md README.md tools/commits_lab11.sh
git add -A && { git diff --cached --quiet || git commit -q -m "Lab 11: archivos restantes"; }
git tag v1.1-mcp
echo "Listo. Suba con: git push origin lab11-mcp --tags"
