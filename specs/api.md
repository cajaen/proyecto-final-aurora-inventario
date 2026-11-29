# Contratos de aplicación

Mercadex usa vistas web y formularios protegidos por sesión. Estos contratos describen las operaciones del dominio y permiten exponer una API futura sin cambiar sus reglas.

| Operación | Entrada principal | Resultado |
|---|---|---|
| Consultar producto | texto, categoría, orden y vista | catálogo con imagen, existencia y vigencia |
| Mantener producto | identificación, presentación, costos y reglas de vigencia | producto auditado |
| Registrar recepción | proveedor, ubicación, fecha y líneas con lote | borrador sin afectar inventario |
| Confirmar recepción | identificador del borrador | lotes, existencias y movimientos aumentados atómicamente |
| Registrar salida | destinatario, origen, motivo y productos | borrador de despacho |
| Confirmar salida | identificador del borrador | asignación FEFO y disminución atómica por lote |
| Cambiar estado de lote | estado y observación | disponibilidad actualizada y evento de auditoría |
| Aplicar ajuste | producto, lote, ubicación, variación y motivo | existencia corregida y movimiento trazable |
| Mantener destinatario | identidad, contacto, dirección y estado | destinatario disponible para despachos |
| Exportar reporte | categoría, tipo y fechas | archivo CSV o PDF filtrado |

## Errores del dominio

- Producto perecedero sin lote o vencimiento: recepción rechazada.
- Fecha de producción posterior al vencimiento: lote inválido.
- Existencia o vigencia insuficiente: salida permanece en borrador.
- Lote en cuarentena, bloqueado, retirado o vencido: no participa en FEFO.
- Documento confirmado o anulado: no puede confirmarse nuevamente.
- Variación que produce saldo negativo: ajuste rechazado.
- Rol insuficiente: respuesta HTTP 403.
