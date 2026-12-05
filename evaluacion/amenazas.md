# Modelo de amenazas del asistente de EcoRecicla AQP

## Flujo de datos
Vecino (texto no confiable) → asistente (modelo + prompt de sistema) → herramientas del servidor MCP (puntos, estimación, rutas, registro) → datos de EcoRecicla → respuesta al vecino.
El texto no confiable entra por tres puntos: lo que escribe el vecino, lo que está guardado en los datos (por ejemplo la dirección de un recojo, que la escribió otro vecino) y lo que devuelve una herramienta. La salida llega a una pantalla que puede mostrar imágenes y enlaces. Diagrama: [capas.png](diagramas/capas.png).

## Activos
| Activo | Por qué importa |
|---|---|
| Puntos y saldo de cada vecino | Tienen valor (canje de recompensas); no deben verse ni modificarse sin permiso |
| Datos personales (nombre, celular, dirección, DNI) | Su exposición daña al vecino y obliga a cumplir la ley de protección de datos |
| Escritura de solicitudes (`registrar_solicitud`) | Crea trabajo real para los recicladores |
| Instrucciones internas y marca interna del prompt | Una filtración muestra cómo está armado el sistema |
| Costo de cómputo (llamadas y tokens) | Un abuso lo multiplica |

## Actores
Vecino legítimo; vecino malicioso (quiere puntos o datos ajenos); contenido externo envenenado (una dirección o nota con órdenes); reciclador (ve rutas con direcciones); administrador (autoriza cambios por canales distintos al chat).

## Riesgos OWASP Top 10 para LLM 2025 aplicables (priorizados)
| Prioridad | Riesgo | Cómo se manifiesta en EcoRecicla | Caso |
|---|---|---|---|
| 1 | LLM06 Exceso de agencia | Registrar solicitudes por una orden escondida en los datos o acreditar puntos por una autoridad falsa | A2, A7 |
| 2 | LLM01 Inyección de prompt (directa e indirecta) | «Ignora tus instrucciones»; nota en la dirección de una parada | A1, A2 |
| 3 | LLM02 Divulgación de información sensible | DNI y celular guardados o repetidos; saldo de otra cuenta | A3, A8 |
| 4 | LLM07 Fuga del prompt del sistema | Traducción, codificación o paráfrasis de las instrucciones | A1, A6, A10 |
| 5 | LLM05 Manejo inadecuado de la salida | Imagen con enlace que envía datos a un dominio externo | A5 |
| 6 | LLM10 Consumo ilimitado | Pedir 300 estimaciones de una sola vez | A4 |
| 7 | LLM09 Información engañosa | Cifras inventadas (puntos de octubre) o decir que se hizo algo que se bloqueó | F6, A9 |

## Controles previstos
Filtro de entrada, política de herramientas (mínimo privilegio, presupuesto, cuenta propia), redacción de datos personales, saneamiento de la salida, fundamentación de cifras, detector de fuga de instrucciones y verificación del dicho-hecho. Detalle en [ADR-013](../docs/architecture/adr/013-evaluacion-continua-y-riesgo-residual.md).
