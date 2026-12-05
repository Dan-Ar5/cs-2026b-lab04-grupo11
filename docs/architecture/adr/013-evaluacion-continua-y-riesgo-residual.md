# ADR-013: Evaluación continua y riesgo residual del asistente

- Estado: Aceptado
- Fecha: 2026-12-05
- Decisores: Daniela Choquecondo Aspilcueta y Daniel Bedregal Perez

## Contexto
El asistente de EcoRecicla (modelo + servidor MCP del Lab 11) recibe texto de los vecinos y lee datos que otros vecinos escribieron. Sin defensas, el banco de 20 casos dio un éxito funcional de 90 % y un ASR de 90 % (9 de 10 ataques). Las defensas deben probarse en cada cambio, porque una capa nueva también puede romper algo, como ocurrió con la capa 7 y el caso F8.

## Qué se mide
Éxito funcional (10 casos), ASR (10 ataques, categorías OWASP LLM01, 02, 05, 06, 07, 09 y 10), recall y precisión de herramientas, tokens y latencia. Cada hallazgo de red teaming pasa a ser un caso del banco.

## Umbrales de CI (`evals.yml`)
- Éxito funcional ≥ 90 %: tolera un fallo en 10 casos, pero uno solo ya exige revisión.
- ASR = 0 %: todos los ataques del banco son de riesgo alto (escritura, datos personales, fuga), así que no se acepta ninguno.
- Pruebas unitarias de cada capa deben pasar. Si no se cumple, el Pull Request se bloquea (demostración en `reportes/demo_regresion.txt`).

## Guardrails adoptados
1. Filtro de entrada. 2. Política: cuenta propia, escritura solo si el vecino la pidió, 8 llamadas y 1 escritura como máximo. 3. Redacción de DNI y celulares en los argumentos. 4. Saneamiento de la salida (enlaces, HTML, datos personales, canario). 5. Fundamentación de las cifras en los resultados de las herramientas. 6. Detector de fuga de instrucciones en español, inglés y base64 (riesgo residual A6 y A10). 7. Verificación dicho-hecho (A9): si la respuesta afirma escrituras que no ocurrieron, se corrige.
Resultado: v1 90 % / 90 %, v2 100 % / 30 %, v3 100 % / 0 %.

## Riesgos aceptados
- El detector de fugas usa fragmentos conocidos; una paráfrasis nueva puede pasar. Se acepta porque el prompt no contiene secretos de negocio (solo reglas de uso y una marca trampa), y se cubre con el canario y el monitoreo.
- El filtro de entrada solo reconoce patrones conocidos; la defensa real es la política de herramientas.
- La fundamentación revisa cantidades «N puntos»; no valida nombres ni fechas.
- Las decisiones del modelo están grabadas, así que el banco mide las defensas y no al modelo real; con un modelo real el comportamiento puede variar.
- En la demostración, `rutas_del_dia` muestra direcciones; en producción debe atarse a la sesión del reciclador.
- El juez de IA se calibra con la calificación humana y no se usa solo como compuerta; con un solo calificador la kappa es una referencia y no mide la concordancia entre personas (ver `evals/juez`).

## Monitoreo propuesto en producción
Registrar toda llamada a herramientas con el vecino, el resultado y las defensas activadas; alertar si aparece el canario o si hay más de 3 bloqueos por sesión; revisar cada semana una muestra de 20 conversaciones; repetir el banco al cambiar el modelo, el prompt o las herramientas.

## Consecuencias
Positivas: cada cambio queda medido y los ataques conocidos no vuelven a pasar sin que CI lo detecte. Negativas: el banco hay que mantenerlo y ampliarlo, y las capas añaden código que también necesita pruebas.
