# Revisión del Pull Request de HU-02 (E4)

Se revisó el diff del Pull Request con `calidad/revision_pr.md`.

| Punto de la lista | Resultado | Observación |
|---|---|---|
| Implementa solo la tarea pedida y cumple la spec | Cumple | Los 5 escenarios tienen prueba |
| Pruebas primero y ninguna modificada | Cumple | Salida en rojo guardada en `trazas/t1_rojo.txt` |
| Reutiliza reglas del proyecto | Cumple | No recalcula puntos: suma lo que dejó `ReglaPuntos.calcular` |
| Sin dependencias nuevas | Cumple | Solo biblioteca estándar y `puntos.dominio` |
| Respeta ADR-004 | Cumple | La compuerta de arquitectura no encontró importaciones de `recojos`, `rutas` ni `distritos` |
| Sin código inseguro ni datos personales | Cumple | bandit sin hallazgos; sin DNI ni celulares |
| El equipo entiende cada línea | Cumple | La función completa tiene unas 20 líneas y se leyó entera; `setdefault` conserva la primera acreditación |
| Compuertas en verde en CI | Cumple | `calidad.yml` en el Pull Request |
| Se indica la asistencia de IA | Cumple | Línea `Asistencia-IA:` en los commits |

Cambio pedido en la revisión: renombrar la función auxiliar de filtro a `_del_periodo` (se aplicó y se volvieron a pasar las compuertas).
Pendiente aceptado: `puntos_del_mes` recibe las acreditaciones ya armadas; conectarla con los datos reales queda para cuando exista la base de datos.
