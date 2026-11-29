# Contratos de aplicación

La primera versión utiliza vistas web de Django y formularios protegidos por sesión. Los contratos siguientes delimitan las operaciones que posteriormente podrán exponerse como una API JSON sin cambiar las reglas del dominio.

## Catálogo

| Operación | Entrada principal | Resultado esperado |
|---|---|---|
| Consultar productos | texto, categoría, estado y orden | colección paginada con existencias e imagen principal |
| Consultar producto | identificador o SKU | ficha, galería, categoría, precios y existencias por ubicación |
| Crear producto | datos básicos, imagen cargada o URL | producto persistido y evento de auditoría |
| Actualizar producto | campos modificables | producto actualizado sin alterar su historial de movimientos |

## Proveedores

| Operación | Entrada principal | Resultado esperado |
|---|---|---|
| Consultar proveedores | texto y estado | colección de proveedores coincidentes |
| Asociar producto | proveedor, producto, costo y plazo | relación de abastecimiento vigente |

## Inventario

| Operación | Entrada principal | Resultado esperado |
|---|---|---|
| Confirmar entrada | documento borrador con líneas | aumento atómico de existencias y movimientos de libro mayor |
| Confirmar salida | documento borrador con líneas | disminución atómica si existe cantidad suficiente |
| Aplicar ajuste | producto, ubicación, variación y motivo | nueva existencia y movimiento trazable |

Las operaciones que modifican inventario requieren autenticación. Los documentos confirmados no se editan: cualquier corrección se registra mediante un nuevo ajuste.

## Errores del dominio

- Datos incompletos: se rechaza el formulario y se identifican los campos afectados.
- SKU duplicado: no se crea el producto.
- Existencia insuficiente: no se confirma ninguna línea de la salida.
- Documento previamente confirmado: la operación se rechaza para evitar duplicidad.
- Imagen externa no disponible: la ficha mantiene sus datos y muestra el marcador local.
