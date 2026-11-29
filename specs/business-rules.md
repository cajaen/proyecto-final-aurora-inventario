# Reglas de negocio de Mercadex

## Catálogo y vigencia

1. El SKU identifica de forma única cada producto.
2. Todo producto pertenece a una categoría y define unidad, costo, precio, existencia mínima y condición de almacenamiento.
3. Los productos perecederos requieren lote y fecha de vencimiento en cada recepción.
4. La fecha de producción nunca puede ser posterior al vencimiento.
5. Un lote se identifica de forma única dentro de un producto y conserva su proveedor, recepción, vigencia y estado sanitario.
6. Los estados disponibles son: disponible, cuarentena, bloqueado y retirado.
7. Un lote retirado no puede volver a disponibilidad.

## Recepciones, salidas y ajustes

8. Una recepción o salida comienza como borrador y puede confirmarse una sola vez.
9. Confirmar una recepción aumenta el lote y la existencia agregada de su producto en una única transacción.
10. Un mismo documento puede contener varios lotes del mismo producto, pero no repetir la combinación producto-lote.
11. Las salidas usan FEFO: asignan primero el lote disponible con vencimiento válido más cercano.
12. Un lote vencido, en cuarentena, bloqueado o retirado no puede despacharse.
13. La vigencia restante debe respetar el mínimo definido por producto al momento del despacho.
14. Ninguna operación puede dejar cantidades negativas ni cambios parciales.
15. Un documento confirmado genera movimientos inmutables por producto, lote y ubicación.
16. Los borradores pueden anularse; los documentos confirmados se corrigen mediante ajustes trazables.
17. Cada salida puede identificar un destinatario activo o un destino alternativo.

## Acceso y auditoría

18. El administrador mantiene usuarios y roles; el encargado administra catálogo, proveedores, destinatarios y lotes.
19. El operador registra recepciones, salidas y ajustes; el auditor consulta sin modificar inventario.
20. Crear o editar usuarios, productos, proveedores, destinatarios y estados de lote genera eventos de auditoría.
21. Desactivar una cuenta conserva su historial y evita nuevos inicios de sesión.
