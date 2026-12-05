# Conectar el servidor a un host real
| Host | Archivo | Dónde |
|---|---|---|
| VS Code + GitHub Copilot (modo agente) | `.vscode/mcp.json` | raíz del repo (ya incluido) |
| Claude Code | `.mcp.json` | raíz del repo (ya incluido), o `claude mcp add ecorecicla -- python agentes/mcp/servidor_mcp/ecorecicla_mcp.py` |
| MCP Inspector | — | `npx @modelcontextprotocol/inspector python agentes/mcp/servidor_mcp/ecorecicla_mcp.py` |

Sin claves de API en ningún archivo. Si `python` no es el de su entorno, use la ruta completa (en Windows, `py`).
