# Registro de la sesión con el asistente (E3) — HU-02 puntos del mes

Se trabajó una tarea de `specs/hu-02/tasks.md` por vez, con el prompt de `.claude/commands/implementar-tarea.md`.

| Tarea | Prompt (resumen) | Resultado | Verificación |
|---|---|---|---|
| T1 | «Escribe las pruebas de los 5 escenarios de spec.md; deben fallar» | 9 pruebas en `tests/test_puntos_mensual.py` | `pytest` dio un error de importación porque `Acreditacion` aún no existía (`trazas/t1_rojo.txt`) |
| T2 | «Agrega `Acreditacion` y suma los puntos del mes de un vecino» | Dataclass en `puntos/dominio.py` y `puntos/mensual.py` | Las pruebas de suma pasaron; sin cambios en las pruebas |
| T3 | «Filtra por vecino y por mes» | `_del_periodo` | Pasaron los escenarios 2 y 4 |
| T4 | «Descarta entregas repetidas por solicitud_id» | `setdefault` sobre un diccionario | Pasó el escenario del duplicado; mismo criterio que QA-03 de `CuentaPuntos` |
| T5 | «Valida el mes y corre `verificar.py puntos.mensual`» | `ValueError` con mensaje claro | 8 de 8 compuertas, cobertura 100 % (`trazas/salida_mensual.txt`) |

El asistente no tocó ninguna prueba existente ni agregó dependencias.
