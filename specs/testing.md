# Estrategia de pruebas

| Capa | Cobertura |
|---|---|
| Modelo | imágenes, existencias, fechas, estados y restricciones únicas |
| Servicio | recepción, FEFO, exclusión de vencidos/cuarentena y saldos negativos |
| Vista | autenticación, roles, catálogo, destinatarios, documentos y exportaciones |
| Integración | confirmación completa, asignaciones, movimientos y auditoría |

## Casos críticos automatizados

- Una recepción confirmada crea lote, existencia y movimiento.
- Una salida consume primero el lote válido que vence antes.
- Vencidos y lotes en cuarentena no pueden despacharse.
- Una salida insuficiente no altera ningún saldo.
- Un encargado puede mantener destinatarios y estados de lote.
- Un lote retirado no puede volver a disponibilidad.
- El administrador puede cambiar roles y desactivar cuentas, pero no desactivar su propia sesión.
- Las cuatro vistas del catálogo, los detalles operativos, CSV y PDF responden correctamente.

## Integración continua

GitHub Actions instala dependencias, ejecuta `manage.py check`, confirma que no falten migraciones, recopila archivos estáticos y corre la suite completa. Un cambio no debe integrarse si alguna etapa falla.
