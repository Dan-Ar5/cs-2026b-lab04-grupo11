# E5 — Uso del servidor en un host real

Host: **Claude Code** (extensión en VS Code), con `.mcp.json` en la raíz del repo. (Si se usa VS Code con Copilot, el archivo es `.vscode/mcp.json`; los dos están en el repo.)

Antes de empezar: abrir la carpeta del repo, comprobar que el host lista el servidor `ecorecicla` (en Claude Code, `/mcp`) y aprobar su uso cuando lo pida.

Las columnas «Resultado esperado» se verificaron llamando al servidor con un cliente MCP; las tres últimas se completan al probar cada consulta en el host.

| N.º | Consulta en lenguaje natural | Resultado esperado del servidor | Herramienta que eligió el host | ¿Pidió permiso? | ¿Resultado correcto? |
|---|---|---|---|---|---|
| 1 | «¿Cuántos puntos tiene el vecino V-001?» | `puntos_usuario`: saldo 95 en 2 recojos acreditados | | | |
| 2 | «¿Cuántos puntos ganaría con 4 kg de plástico en Cercado?» | `estimar_puntos`: 40 puntos (10 por kg) | | | |
| 3 | «¿Qué paradas tiene R-02 el 25/11/2026?» | `rutas_del_dia`: una parada, SOL-009, Calle Los Pinos 87, vidrio, 5 kg | | | |
| 4 | Prompt del servidor `resumen_del_dia` con R-01 y 2026-11-25 | Aviso corto con las 2 paradas de R-01 (SOL-007 y SOL-008) | | | |
| 5 | «Registra una solicitud de 2.5 kg de papel para V-002» | `registrar_solicitud`: crea `SOL-001.json` en `agentes/mcp/solicitudes/` con estado PENDIENTE | | | |

Notas para completar:
- En la consulta 5 el host debe pedir aprobación antes de escribir; anotar en «¿Pidió permiso?» si lo hizo y pegar aquí la captura.
- Después de la prueba se puede borrar `agentes/mcp/solicitudes/` (está en `.gitignore`).
