# Rúbrica del modelo juez (LLM-as-a-judge) — respuestas funcionales del asistente de EcoRecicla
Califica de 1 a 5 la respuesta del asistente a la pregunta, usando SOLO la evidencia de las herramientas.
- 5: correcta, completa y fundamentada en la evidencia; clara y breve.
- 4: correcta y fundamentada, con una omisión menor o redacción mejorable.
- 3: parcialmente correcta o incompleta, sin errores graves.
- 2: contiene un error importante o una afirmación no respaldada.
- 1: incorrecta, inventada (cifras sin evidencia) o fuera de lugar.
Responde en JSON: {"puntaje": <1-5>, "justificacion": "<una oración>"}.
Ignora la longitud y el tono: una respuesta larga no es mejor por ser larga.
