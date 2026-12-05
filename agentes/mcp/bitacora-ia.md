# Bitácora de uso de IA — Lab 11

Asistente: Claude (conversación de claude.ai del 03/12/2026). Las decisiones de la trayectoria del agente fueron escritas por el asistente y las herramientas se ejecutaron de verdad; la aprobación de la corrida grabada es simulada (con `--consola` se responde de verdad).

| N.º | Qué se pidió | Qué devolvió el asistente | Qué se verificó o corrigió |
|---|---|---|---|
| 1 | Leer la guía del Lab 11 y el ejemplo de AgroConecta y adaptarlos a EcoRecicla (caso 10) | Plan de catálogo: puntos_usuario, rutas_del_dia, estimar_puntos y la escritura registrar_solicitud, con datos armados con las clases reales de `src/` | Se revisó que el servidor llame al dominio (`ReglaPuntos.calcular`, `CuentaPuntos`, `Distrito`, `Solicitud`) y no copie su lógica |
| 2 | Primer servidor y datos de demostración | Servidor y `datos_demo.py` con 11 solicitudes en distintos estados | **Corrección de código:** la ruta del día incluía paradas ya acreditadas porque se agregaban todas las del reciclador; se filtró a las ASIGNADA y se escribió la prueba `test_ruta_solo_incluye_paradas_por_recoger` |
| 3 | Pruebas de contrato | 27 pruebas pasaron a la primera | **Corrección de código:** al llamar a mano `puntos_usuario("V-004")` el servidor lanzó `KeyError`, porque los vecinos sin recojos no tenían cuenta; se crearon las cuentas para todos y se agregó `test_vecino_sin_recojos_tiene_saldo_cero` |
| 4 | Regla nueva del auditor para texto libre sin límite | Primera versión que ignoraba parámetros llamados vecino, fecha, etc. | Se descartó: esa lista dejaba pasar justo lo que la regla debe detectar. Se pusieron `maxLength` a todos los textos del servidor y se quitó la excepción |
| 5 | Medir el costo del catálogo antes y después | Primera comparación: −30 % | **Comparación injusta:** la v1 no publicaba esquema de salida y la final sí. Se tipó también la v1 y la reducción real fue −44,9 % (1606 a 885 tokens) |
| 6 | Redactar ADR-011, README y este análisis | Borradores | Se contrastaron las cifras con `trazas/*.json` y con la salida de pytest |
