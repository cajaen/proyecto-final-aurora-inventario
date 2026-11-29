# Criterios de aceptación

## Catálogo

- Un usuario autenticado puede buscar por nombre, SKU o código de barras.
- Puede filtrar por categoría y ordenar resultados.
- Puede alternar entre cuadrícula, lista, detalles y vista compacta.
- Las imágenes mantienen dimensiones estables y muestran un marcador si fallan.

## Inventario

- Confirmar una entrada aumenta existencias y crea movimientos.
- Confirmar una salida reduce existencias y crea movimientos.
- Una salida superior a la existencia disponible es rechazada sin cambios parciales.
- Las existencias se consultan por producto y ubicación.
- Un operador puede guardar una entrada o salida como borrador.
- Un documento puede incluir varios productos sin repetirlos.
- Un ajuste exige una variación distinta de cero y un motivo.

## Seguridad

- Las pantallas funcionales requieren autenticación.
- Las operaciones registran el usuario responsable.
- El auditor puede consultar movimientos, pero no abrir formularios operativos.
- Las credenciales de producción no se almacenan en el repositorio.
