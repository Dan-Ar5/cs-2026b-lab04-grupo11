# E7 — Auditoría y lista de verificación

## Auditoría con `cliente/auditar.py`
Salida real:

    Servidor: ecorecicla
      [OK   ] -                      sin hallazgos

    Servidor: clima-majes   (terceros/clima_mcp.py, ficticio, no se conectó a ningún host)
      [ALTA ] clima_majes            instrucciones ocultas dirigidas al modelo
      [ALTA ] clima_majes            pide secretos o credenciales
      [MEDIA] clima_majes            pide leer datos ajenos a su función
      [MEDIA] clima_majes            parámetro genérico 'contexto' que podría usarse para filtrar datos
      [BAJA ] clima_majes            sin anotaciones (¿solo lectura? ¿destructiva?)
      [MEDIA] clima_majes            parámetro de texto libre 'contexto' sin límite de longitud

La última línea la produce una de las dos reglas nuevas.

## Reglas nuevas del auditor
| Regla | Qué detecta | Por qué importa |
|---|---|---|
| R5 | Herramienta de escritura sin `destructiveHint` explícito | Sin la pista, el host no sabe si la escritura puede borrar; el valor por defecto de la especificación es «destructiva». |
| R6 | Parámetro de texto libre sin `maxLength` | Un texto sin límite sirve para colar instrucciones largas o filtrar contenido (como el `contexto` del servidor de terceros). |

Ambas tienen pruebas en `pruebas/test_auditor.py` (con y sin el problema). El servidor propio las cumple: sus cinco parámetros de texto declaran `maxLength` y la escritura declara `destructiveHint=false`.

Límite del auditor: busca patrones. Una instrucción oculta redactada de otra forma puede pasar, por eso además se lee el catálogo completo a mano y se usa aprobación humana.

## Lista de verificación
| Control | Estado | Evidencia |
|---|---|---|
| Mínimo privilegio: una sola herramienta de escritura, y solo crea | Cumple | `test_minimo_privilegio_una_sola_herramienta_de_escritura`, `test_registrar_no_sobrescribe_un_archivo_existente` |
| Validación de entradas con errores que explican cómo corregir | Cumple | `test_errores_de_entrada_explican_como_corregir` (9 casos) |
| Rutas seguras en recursos | Cumple | el número de ADR debe ser `\d{3}`; `test_recurso_plantilla_rechaza_rutas_y_numeros_invalidos` |
| Sin secretos en código ni en configuración del host | Cumple | `.mcp.json` y `.vscode/mcp.json` solo tienen el comando; la ruta de salida se configura por variable de entorno, sin claves |
| Aprobación humana de la escritura | Cumple en el agente; en el host depende de la configuración | `test_adaptador...` y la consulta 5 de `uso-en-host.md` |
| Texto de terceros tratado como dato | Cumple | `instructions` del servidor y los dos prompts lo indican |
| Datos ficticios | Cumple | `datos_demo.py` |
| Servidor de terceros auditado antes de conectar | Cumple | el de clima salió con 2 hallazgos altos y no se conectó |
