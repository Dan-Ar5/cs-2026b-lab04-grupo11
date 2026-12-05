# Lista de verificación para revisar código asistido por IA (EcoRecicla AQP)
- [ ] El cambio implementa SOLO la tarea pedida y coincide con spec.md (criterios de aceptación).
- [ ] Las pruebas se escribieron antes y fallaban; ninguna prueba existente fue modificada.
- [ ] Reutiliza funciones del proyecto (ReglaPuntos, CuentaPuntos) en lugar de duplicar reglas de negocio.
- [ ] Ninguna dependencia nueva fuera de la lista aprobada (¿existe realmente el paquete?).
- [ ] Respeta ADR-004: `puntos` no importa de `recojos`, `rutas` ni `distritos`.
- [ ] Sin shell=True, eval, exec, rutas o SQL armados con datos externos, ni secretos ni DNI o celulares reales.
- [ ] El equipo entiende y puede explicar cada línea (si no, no se fusiona).
- [ ] Compuertas de calidad en verde en la integración continua.
- [ ] El commit indica la asistencia de IA (línea `Asistencia-IA:` o nota en el PR).
