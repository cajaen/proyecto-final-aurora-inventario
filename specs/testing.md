# Estrategia de pruebas

## Capas

| Capa | Propósito | Ejemplos |
|---|---|---|
| Modelo | comprobar cálculos y restricciones | suma por ubicación, imagen principal, mínimo de inventario |
| Servicio | proteger reglas transaccionales | entrada, salida sin saldo suficiente, ajuste |
| Vista | validar acceso y presentación | sesión obligatoria, filtros, cuatro modos de catálogo |
| Integración | recorrer una operación completa | documento confirmado, existencias y auditoría |

## Criterios mínimos del incremento inicial

- El sistema de diagnóstico de Django termina sin advertencias propias del proyecto.
- Todas las pruebas automatizadas pasan con una base aislada.
- No se crean movimientos parciales cuando una salida falla.
- Cada modo del catálogo responde y conserva los productos filtrados.
- Una imagen externa inválida no rompe la vista.

## Automatización

El flujo de integración continua instala dependencias, ejecuta el diagnóstico, comprueba que no falten migraciones y corre `pytest`. Una solicitud de cambio no debe integrarse si cualquiera de estas etapas falla.
