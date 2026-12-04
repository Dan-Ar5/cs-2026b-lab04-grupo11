# E6 — Análisis del protocolo y del costo de contexto

Traza: la consulta de Rosa Quispe del agente del Lab 10 pasando por `cliente/espia.py` (`trazas/mcp_trafico.jsonl`). El diagrama se generó con `cliente/traza_mcp.py` y se renderizó con mermaid-cli (`diagramas/secuencia_mcp.png`).

![secuencia](diagramas/secuencia_mcp.png)

## Métricas medidas
| Pregunta | Respuesta según la traza |
|---|---|
| ¿Cuántos mensajes? | 16 mensajes JSON-RPC (10 029 bytes) para responder la consulta |
| ¿Dónde se va el tiempo? | En arrancar el servidor: ~566 ms en `server/discover`. `tools/list` ~1,2 ms, `resources/read` ~1,8 ms y las 5 llamadas a herramientas entre 1,0 y 2,6 ms |
| ¿Hubo errores? | 1, de negocio (`isError: true`): el agente pasó «Rosa» en vez de V-001 y se corrigió con el mensaje del servidor |
| ¿Sesión? | No hay `initialize`: cada petición lleva la versión del protocolo en `_meta` (especificación 2026-07-28) |

![métricas](diagramas/metricas_mcp.png)

## Optimización del catálogo
Se midió con `cliente/medir_catalogo.py` (tokens ≈ caracteres / 4 de la definición de cada herramienta).

| Versión | Herramientas | Tokens aprox. |
|---|---|---|
| v1 (línea base en `diseno/baseline/`) | 6: puntos_usuario, regla_de_puntos, estimar_puntos, rutas_del_dia, solicitudes_por_estado, registrar_solicitud | 1606 |
| Final | 4: puntos_usuario, estimar_puntos, rutas_del_dia, registrar_solicitud | 885 |

Qué cambió: (1) `regla_de_puntos` se convirtió en el recurso `ecorecicla://reglas/puntos`, porque es contexto estable; (2) se eliminó `solicitudes_por_estado`, que ninguna consulta del caso necesitaba; (3) las descripciones se acortaron a una o dos frases con el formato de cada parámetro. Reducción: **44,9 %** del contexto que se paga en cada llamada al modelo. Las dos herramientas que se quitaron explican la mayor parte; el resto viene de las descripciones.

## ¿Siguió el agente eligiendo bien?
Con la trayectoria grabada, el agente obtuvo las mismas respuestas con ambos catálogos (salvo el paso del recurso, que no existe en la v1). Esa prueba no mide si un modelo real elige bien, porque las decisiones están grabadas. Eso se comprueba en las 5 consultas de `uso-en-host.md`.
