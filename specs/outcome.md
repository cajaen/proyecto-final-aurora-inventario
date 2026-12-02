# Problema y resultado esperado

## Problema

Mercadex funciona como distribuidor de mercancía y no contaba con un sistema centralizado para conocer la existencia real de sus productos. La información dispersa dificultaba responder cuántas unidades había disponibles, dónde estaban almacenadas, a qué lote pertenecían y cuánto tiempo de vigencia conservaban los productos perecederos.

Esta falta de trazabilidad aumentaba el riesgo de:

- despachar mercancía vencida o retenida;
- registrar salidas superiores a la existencia disponible;
- perder el origen de un lote o su destinatario;
- detectar tarde productos próximos a vencer;
- dedicar demasiado tiempo a buscar información entre registros separados.

## Outcome

El usuario dispone de un espacio único para consultar y controlar la mercancía desde su recepción hasta el despacho. Mercadex permite localizar un producto, conocer su existencia por ubicación y lote, revisar su vigencia, separar mercancía no apta y reconstruir cada movimiento con su responsable y destinatario.

El resultado esperado para cada perfil es:

| Perfil | Resultado que obtiene |
|---|---|
| Administrador | Controla usuarios, roles y acceso sin eliminar el historial operativo. |
| Encargado | Mantiene catálogo, proveedores, destinatarios, lotes y estados sanitarios. |
| Operador | Registra recepciones, despachos y ajustes con validaciones automáticas. |
| Auditor | Consulta existencias, vigencia, trazabilidad y reportes sin alterar datos. |

## Indicadores de éxito

- El catálogo permite localizar mercancía por nombre, SKU, código o categoría.
- Toda recepción perecedera conserva lote y fecha de vencimiento.
- Ninguna operación confirmada deja existencias negativas o cambios parciales.
- Las salidas seleccionan primero el lote válido con vencimiento más cercano mediante FEFO.
- Los lotes vencidos, en cuarentena, bloqueados o retirados quedan fuera del inventario despachable.
- Cada variación confirmada conserva producto, lote, ubicación, referencia, usuario y fecha.
- El panel permite reconocer inventario bajo, vencimientos y mercancía retenida sin revisar registros manualmente.
- Los reportes CSV y PDF reproducen los filtros utilizados en pantalla.

## Límite del alcance

Mercadex controla mercancía recibida, almacenada y despachada. El producto no incluye órdenes de compra, facturación, pagos ni comercio electrónico.
