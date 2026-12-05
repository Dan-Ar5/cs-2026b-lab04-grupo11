# ADR-012: Política de uso de asistentes de IA en el desarrollo

- Estado: Aceptado
- Fecha: 2026-12-04
- Decisores: Daniela Choquecondo Aspilcueta y Daniel Bedregal Perez

## Contexto
Al implementar HU-02 (puntos del mes) probamos primero un prompt vago y el borrador que salió importaba un paquete que no existe, usaba `pickle` y `eval`, e incluso importaba el módulo de recojos, con lo que rompía el ADR-004. Pasaba solo 2 de las 8 compuertas. Con una especificación, pruebas primero y AGENTS.md, la versión final pasó 8 de 8. Necesitamos reglas para que el código asistido por IA entre al repositorio con el mismo nivel de exigencia que el escrito a mano.

## Alternativas consideradas
1. Prohibir la IA: se pierde la ayuda en tareas repetitivas y de pruebas, y igual se usaría sin avisar.
2. Usarla libremente y revisar "a ojo": la revisión humana se cansa y no detectó a tiempo el paquete inexistente.
3. Usarla con especificación, TDD, compuertas automáticas y revisión humana (elegida).

## Decisión
- Toda historia se especifica en `specs/<hu>/` (spec con criterios Gherkin, plan, tareas) antes de pedir código.
- Se pide una tarea a la vez, con la prueba primero. Las pruebas existentes no se modifican para que pasen.
- `AGENTS.md` fija contexto, reglas y prohibiciones; `.claude/commands` y `.github/prompts` guardan el prompt reutilizable.
- Compuertas automáticas en cada Pull Request (`calidad.yml`): dependencias aprobadas, pruebas, cobertura de al menos 85 %, ruff, bandit, radon (máximo B), secretos y arquitectura (ADR-004).
- Revisión humana obligatoria con `calidad/revision_pr.md`; quien aprueba debe poder explicar cada línea.
- Los commits con ayuda de IA llevan la línea `Asistencia-IA:`. Nunca se pegan datos personales reales ni claves en un prompt.

## Consecuencias
- Positivas: los defectos típicos (dependencias inventadas, código inseguro, saltarse la arquitectura) se detectan antes de la revisión; el trabajo queda trazable.
- Negativas / riesgos: las compuertas no prueban que el código sea correcto en lo que las pruebas no cubren; escribir la especificación toma tiempo al inicio; hay que mantener la lista de dependencias aprobadas.
