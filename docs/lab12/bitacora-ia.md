# Bitácora de uso de IA — Lab 12 (HU-02 puntos del mes)

Asistentes: Claude y GitHub Copilot (modo agente) en VS Code, entre el 03 y el 05/12/2026. Todo el código pasó por las compuertas de `calidad/verificar.py` antes de aceptarse.

| N.º | Qué se pidió | Qué devolvió el asistente | Qué se verificó o corrigió |
|---|---|---|---|
| 1 | Armar un borrador de partida sin contexto, como el que da un prompt vago («haz una función que calcule los puntos del mes de un vecino»), siguiendo los defectos típicos del ejemplo del docente | `puntos_v0.py`: importa `puntos_helper` (paquete que no existe), usa `pickle` y `eval`, calcula `peso_kg * 10` en vez de usar la regla del distrito e importa `recojos` | Las compuertas lo detectaron todo: dependencias (paquete inexistente y `pickle`), bandit (B301 y B307), pruebas, ruff y arquitectura (ADR-004). Pasó 2 de 8 |
| 2 | Quitar solo la dependencia inventada y volver a probar | `puntos_v1.py`. **Error de la IA:** al editar se borró también el `import pickle` y el archivo quedó con un nombre sin definir | Lo marcó ruff (F821) y las pruebas seguían fallando; se rehízo el archivo dejando solo el cambio pedido. Con eso siguió en 2 de 8: arreglar un síntoma no arregla el diseño, así que se decidió escribir primero la especificación |
| 3 | Escribir `specs/hu-02` (Gherkin, plan y tareas) con AGENTS.md | Spec con 5 escenarios, entre ellos el de la misma solicitud acreditada dos veces | Se revisó contra `CuentaPuntos.acreditar` (QA-03) y contra el ADR-004: Puntos no puede importar Recojos, por eso se creó `Acreditacion` con solo UUID |
| 4 | Pruebas primero (T1) | `tests/test_puntos_mensual.py` con 9 casos | Corrió en rojo (`trazas/t1_rojo.txt`, error de importación) antes de escribir el código |
| 5 | Implementar T2 a T5 | `puntos_del_mes` con `setdefault` por `solicitud_id` | Compuertas 8 de 8, cobertura 100 %, radon A. Se comprobó a mano el caso borde del duplicado |
| 6 | Revisar el diff con `revision_pr.md` | Lista con una observación: la función de filtro quedó con nombre poco claro | Se renombró a `_del_periodo` y se volvieron a pasar las compuertas |
