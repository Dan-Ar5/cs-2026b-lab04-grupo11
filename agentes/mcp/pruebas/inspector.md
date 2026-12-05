# E3 — Evidencias de MCP Inspector

Comando (desde la raíz del repo):

    npx @modelcontextprotocol/inspector python agentes/mcp/servidor_mcp/ecorecicla_mcp.py

Abrir la dirección que imprime en la terminal (incluye un token de acceso) y activar el interruptor «Connected». La versión 2.17.0 del Inspector se conecta con el protocolo 2025-11-25; el servidor acepta ese modo de compatibilidad.

## Captura 1 — Catálogo (pestaña Tools → List Tools)
![captura 1](capturas/inspector-1-catalogo.png)
Comentario: se ven las 4 herramientas. «Registrar solicitud de recojo» está seleccionada: es la única sin la etiqueta READ-ONLY y su descripción dice que solo crea un archivo nuevo.

## Captura 2 — Llamada correcta (puntos_usuario con `V-001`)
![captura 2](capturas/inspector-2-llamada-ok.png)
Comentario: devuelve la salida estructurada (Rosa Quispe, Cercado, saldo 95) y el historial marca la ejecución como OK.

## Captura 3 — Llamada con error (puntos_usuario con `Rosa`)
![captura 3](capturas/inspector-3-llamada-error.png)
Comentario: aparece «Tool Error» con el mensaje «Código de vecino inválido 'Rosa': use el formato V-001 (códigos válidos: V-001, V-002, V-003, V-004)», es decir, explica cómo corregir.

## Comprobación extra del recurso plantilla
En Resources → Templates, `ecorecicla://adr/{numero}`: con `001` devuelve el ADR-001; con `../../secretos` devuelve error y no lee ningún archivo.
