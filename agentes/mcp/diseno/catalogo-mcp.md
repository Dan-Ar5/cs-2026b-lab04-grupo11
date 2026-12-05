# E1 — Catálogo MCP de EcoRecicla AQP

Qué se publica del sistema y con qué primitiva. La regla que seguimos: lo que el modelo calcula o consulta con parámetros es una herramienta; lo estable que conviene tener a mano es un recurso que elige la aplicación; lo que el usuario dispara por comando es un prompt.

| Capacidad | Primitiva | ¿Escribe? | Justificación |
|---|---|---|---|
| Saldo de puntos de un vecino | Herramienta `puntos_usuario(vecino)` | No | El modelo debe elegir el vecino; usa `CuentaPuntos` del dominio. |
| Puntos que ganaría un recojo | Herramienta `estimar_puntos(distrito, peso_kg)` | No | Cálculo con parámetros; usa `ReglaPuntos.calcular`, así el modelo no multiplica por su cuenta. |
| Paradas por recoger de un reciclador | Herramienta `rutas_del_dia(reciclador, fecha)` | No | Solo devuelve solicitudes ASIGNADA (las canceladas y recogidas no entran, como en el diagrama de estados). |
| Crear una solicitud de recojo | Herramienta `registrar_solicitud(vecino, material, peso_kg, direccion)` | Sí, solo crea | Única escritura. Genera un archivo `SOL-NNN.json` nuevo en modo exclusivo; nunca edita ni borra. |
| Puntos por kg de cada distrito | Recurso `ecorecicla://reglas/puntos` | No | Contexto estable; no hace falta una herramienta para leerlo (así el catálogo es más corto). |
| Estados de la solicitud | Recurso `ecorecicla://estados-solicitud` | No | Mismo diagrama de estados del Lab 05, en formato que el agente puede leer. |
| ADR del proyecto | Recurso plantilla `ecorecicla://adr/{numero}` | No | Decisiones 001 a 004 y 011; el número se valida con 3 dígitos. |
| Criterios de aceptación de una historia | Prompt `criterios_aceptacion(historia)` | No | Plantilla del Lab 09 (Gherkin, INVEST); la invoca el usuario. |
| Aviso diario al reciclador | Prompt `resumen_del_dia(reciclador, fecha)` | No | Plantilla de "resumen del día" que pide la guía para el caso. |

## Descripciones escritas antes de programar
- `puntos_usuario`: «Saldo de puntos de un vecino. vecino: código con formato V-001.» Devuelve nombre, distrito, saldo y solicitudes acreditadas.
- `estimar_puntos`: puntos de un recojo de `peso_kg` (0 a 100) en un distrito según la regla vigente.
- `rutas_del_dia`: paradas por recoger de un reciclador (R-01) en una fecha AAAA-MM-DD; omite canceladas y recogidas.
- `registrar_solicitud`: crea una solicitud PENDIENTE en un archivo nuevo; material PAPEL, CARTON, PLASTICO, VIDRIO o METAL; peso 0 a 100; dirección opcional de hasta 120 caracteres.

## Por qué la escritura no causa daño irreversible
1. Solo crea archivos: se abre con modo `x`, que falla si el archivo ya existe, así que no puede sobrescribir.
2. No borra ni modifica solicitudes existentes, ni toca puntos ni rutas; la solicitud queda PENDIENTE y el flujo normal de Recojos sigue decidiendo.
3. Rechaza distritos no habilitados (criterio CA-2 de la HU-01), pesos fuera de rango y direcciones largas.
4. El host pide aprobación humana antes de ejecutarla (anotaciones `readOnlyHint=false`, `destructiveHint=false`) y, si alguien se equivoca, basta borrar el archivo creado.

## Decisión de contexto
Una primera versión tenía 6 herramientas con descripciones largas (~1606 tokens). Las reglas de puntos pasaron a recurso y se eliminó la búsqueda genérica por estado; ver `protocolo.md`.
