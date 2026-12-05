# AGENTS.md — EcoRecicla AQP (reglas para asistentes y agentes de código)

## Contexto
Monolito modular en Python (ADR-001). Módulos: recojos, rutas, puntos, distritos y reportes, todos dentro de `src/`.
Los módulos se refieren entre sí solo por identificador UUID (ADR-004): `puntos` no importa `recojos`, `rutas` ni `distritos`.
Cada historia tiene `specs/<hu>/spec.md`, `plan.md` y `tasks.md`: léelos antes de escribir código.
Reglas del dominio que ya existen y no se reescriben: `ReglaPuntos.calcular` (puntos por kilo según el distrito) y
`CuentaPuntos.acreditar` (una solicitud no se acredita dos veces, QA-03).

## Forma de trabajo
1. Una tarea de `tasks.md` a la vez. Primero la prueba (debe fallar), luego el código mínimo para que pase.
2. Reutiliza lo que ya existe antes de crear funciones nuevas.
3. Al terminar explica qué cambiaste, por qué y cómo lo verificaste (salida de las compuertas).
4. Cada tarea es un commit pequeño. Si la hizo una IA, el mensaje termina con `Asistencia-IA: <herramienta>`.

## Compuertas de calidad (todas deben pasar)
`python calidad/verificar.py <modulo>` ejecuta: dependencias aprobadas, pruebas, cobertura ≥ 85 %, ruff, bandit,
radon (máximo B), secretos y arquitectura (ADR-004).

## Prohibido
- Agregar dependencias que no estén en `calidad/dependencias_aprobadas.txt` (verificar que el paquete exista).
- Modificar pruebas existentes para que pasen; usar `shell=True`, `eval`, `exec` o `pickle` con datos externos.
- Importar entre módulos de `src/` saltándose ADR-004.
- Incluir claves, tokens o datos personales reales (DNI, celulares) en código, pruebas o prompts. Los datos son ficticios.
