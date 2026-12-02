# Criterios de aceptación

## Acceso

- Todas las pantallas funcionales requieren autenticación.
- El administrador puede crear, editar y desactivar usuarios sin borrar historial.
- Encargados y operadores acceden solo a las operaciones autorizadas.
- El auditor puede consultar inventario, trazabilidad y reportes, pero no modificar cantidades.

## Catálogo y lotes

- El usuario puede buscar por nombre, SKU o código de barras y alternar entre cuatro vistas.
- Un producto registra marca, presentación, control de vigencia, almacenamiento y días mínimos para despacho.
- La recepción exige lote y vencimiento para productos perecederos.
- El encargado puede cambiar el estado del lote desde la aplicación.
- Un lote retirado no puede reactivarse.
- La ficha del lote muestra origen, ubicación, vigencia, existencia e historial.

## Operaciones

- Confirmar una recepción aumenta existencias y genera movimientos por lote.
- Confirmar una salida asigna lotes mediante FEFO y muestra la asignación en su detalle.
- Los lotes vencidos o no disponibles quedan excluidos del despacho.
- Una salida insuficiente se rechaza sin cambios parciales.
- Los borradores pueden confirmarse o anularse desde su detalle.
- Un ajuste requiere referencia, variación distinta de cero, motivo y responsable.
- Los destinatarios pueden crearse, editarse y desactivarse desde la interfaz.
- La ficha del destinatario muestra una referencia cartográfica cuando existe una dirección y permite abrirla en Google Maps.

## Reportes y calidad

- El panel muestra inventario bajo, vencimientos, cuarentena y actividad reciente.
- Los reportes incluyen lotes próximos a vencer, vencidos y movimientos filtrados.
- CSV y PDF se generan con los filtros activos y contienen el lote cuando aplica.
- El diagnóstico de Django, la comprobación de migraciones y todas las pruebas automatizadas finalizan correctamente.
