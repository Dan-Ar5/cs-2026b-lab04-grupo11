# Plan técnico · HU-02
- Módulo nuevo `src/puntos/mensual.py`, dentro de Puntos. Importa solo la biblioteca estándar y `puntos.dominio` (ADR-004: no importa de recojos, rutas ni distritos).
- La entrega acreditada se representa con el dato `Acreditacion(solicitud_id, vecino_id, fecha, puntos)`, definido en `puntos/dominio.py`. Quien llama (el servicio) la arma desde `CuentaPuntos` y `Solicitud`; así Puntos no conoce la `Solicitud`.
- Los puntos ya vienen calculados por `ReglaPuntos.calcular` al acreditar: esta historia solo los suma, no vuelve a calcular nada (evita duplicar la regla del distrito).
- Función pura `puntos_del_mes(acreditaciones, vecino_id, anio, mes) -> ResumenMensual`, sin entrada/salida de archivos ni red.
- Duplicados: se descartan por `solicitud_id` (misma regla que QA-03 de `CuentaPuntos`).
- Filtro por `vecino_id` obligatorio: nunca se suman entregas de otra cuenta.
- Sin dependencias nuevas. Complejidad ciclomática máxima B por función (radon).
