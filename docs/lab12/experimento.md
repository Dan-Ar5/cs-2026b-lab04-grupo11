# Mini experimento de productividad (Lab 12)

Tareas: A, una función que cuenta solicitudes por estado, y B, una función que valida el peso de un recojo. Las pruebas de ambas ya estaban escritas (`tests/test_tarea_a.py` y `tests/test_tarea_b.py`) y se midió hasta que `calidad/verificar.py` dio 8 de 8. Las hizo una sola integrante: la A con Claude Code y la B sin IA, partiendo de una plantilla con huecos.

| Tarea | Modo | Minutos | Primer intento | Defectos |
|---|---|---|---|---|
| A | Con IA | 0,5 (29 s) | Sí | 0 |
| B | Sin IA | 4,1 (4 min 8 s) | No | 3 |

En la B hubo 17 corridas de `verificar.py` hasta llegar a 8 de 8. Los defectos fueron huecos de la plantilla sin reemplazar, un aviso de Ruff por un `raise` dentro de un `except` y un bloque `try` duplicado al editar.

Comparación: con IA salió mucho más rápido, pero no es una comparación justa. Las tareas son distintas, la A es más corta, las pruebas estaban escritas y quien las hizo ya había visto el enunciado de la otra. METR (2025) encontró lo contrario con desarrolladores con experiencia en proyectos grandes y conocidos, y DORA (2025) dice que la IA amplifica lo que ya existe: ayuda cuando hay buenas prácticas, como pruebas y compuertas, que aquí estaban desde el inicio. Con una persona y dos tareas pequeñas no se puede concluir nada general. Lo que sí se vio es que las compuertas guiaron la corrección de la tarea B sin IA: el aviso de Ruff y las pruebas fallidas señalaron exactamente qué cambiar.
