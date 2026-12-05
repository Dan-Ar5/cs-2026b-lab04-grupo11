# HU-02 · Puntos del mes
**Historia.** Como vecino, quiero ver cuántos puntos gané en un mes, para saber cuánto me falta para canjear mis recompensas.

## Criterios de aceptación (Gherkin)
```gherkin
Escenario: Puntos de un mes con entregas
  Dado un vecino con entregas acreditadas el 18 y el 21 de noviembre de 2026 por 35 y 60 puntos
  Cuando consulta sus puntos de noviembre de 2026
  Entonces ve 95 puntos y 2 entregas

Escenario: Solo cuenta el mes consultado
  Dado una entrega acreditada en octubre de 2026 por 20 puntos
  Cuando consulta noviembre de 2026
  Entonces esa entrega no se suma

Escenario: Acreditación duplicada de la misma entrega (caso borde de la guía)
  Dado que la misma solicitud aparece acreditada dos veces por un reintento
  Cuando consulta sus puntos del mes
  Entonces la entrega cuenta una sola vez (regla QA-03)

Escenario: Seguridad, solo sus propios puntos
  Dado entregas acreditadas de otro vecino en el mismo mes
  Cuando consulta sus puntos
  Entonces no se suma ninguna entrega de otro vecino

Escenario: Mes sin entregas o mes inválido
  Cuando consulta un mes sin entregas
  Entonces ve 0 puntos y 0 entregas
  Y si el mes no está entre 1 y 12 se lanza ValueError con un mensaje claro
```

## Fuera de alcance
Canje de recompensas, vencimiento de puntos, acceso a la base de datos (los datos llegan como parámetro) y cualquier dato personal del vecino.
