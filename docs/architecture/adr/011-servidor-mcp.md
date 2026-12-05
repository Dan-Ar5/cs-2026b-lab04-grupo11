# ADR-011: Exponer EcoRecicla mediante un servidor MCP

- Estado: Aceptado
- Fecha: 2026-12-03
- Decisores: Daniela Choquecondo Aspilcueta y Daniel Bedregal Perez

## Contexto
Después del Lab 10, las herramientas del agente estaban escritas dentro de su propio código. Queremos que el agente del equipo, Claude Code y VS Code con Copilot usen las mismas consultas de puntos y rutas sin reescribirlas para cada uno (N agentes × M fuentes). Se mantiene la modificabilidad del ADR-001: el servidor debe llamar a los módulos solo por su interfaz pública y por UUID (ADR-004).

## Alternativas consideradas
1. API REST directa: sirve para apps, pero cada agente tendría que escribir su adaptador y su descripción de herramientas.
2. Function calling dentro del agente (Lab 10): rápido, pero las herramientas quedan atadas a ese agente.
3. Servidor MCP (elegida): se publica una vez y cualquier host compatible lo descubre en tiempo de ejecución.

## Decisión
Servidor MCP con el SDK oficial de Python (`mcp` versión 2), protocolo 2026-07-28 y transporte stdio.
- **Se expone:** `puntos_usuario`, `estimar_puntos`, `rutas_del_dia` (solo lectura) y `registrar_solicitud` (única escritura, solo crea archivos nuevos); tres recursos (reglas de puntos, estados de la solicitud, ADR) y dos prompts del Lab 09.
- **No se expone:** cambiar o borrar solicitudes, acreditar o modificar puntos, configurar distritos y reglas, datos personales reales (celular), ni búsquedas genéricas.
- **Controles:** validación de entradas con errores explicativos, `maxLength` en los textos, anotaciones en la escritura, aprobación humana, recurso ADR con número de 3 dígitos, sin claves de API y auditor propio para servidores de terceros.
- **Transporte:** stdio, porque el servidor es local y no necesita red. Streamable HTTP queda para cuando haya que compartirlo, con OAuth 2.1.

## Consecuencias
- Positivas: una sola definición de herramientas para todos los hosts; el catálogo de 4 herramientas cuesta ~885 tokens por llamada; pruebas de contrato sin LLM.
- Negativas / riesgos: las anotaciones son pistas del servidor y no garantías; los datos de demostración son ficticios y habrá que conectar los repositorios reales; el protocolo evoluciona rápido (la versión 2026-07-28 eliminó `initialize`), así que conviene fijar la versión del SDK.
