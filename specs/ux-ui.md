# Especificación de experiencia e interfaz

## Principios

1. Fondo blanco permanente y jerarquía basada en grises claros.
2. Azul como color de acción; violeta y verde solo como apoyo semántico.
3. Transparencia y desenfoque reservados para navegación, barra superior y controles flotantes.
4. Contenido operativo dentro de superficies claras, legibles y de alto contraste.
5. Iconografía coherente mediante Lucide; no se usan emojis como controles.

## Catálogo tipo explorador

El usuario puede alternar sin perder filtros entre:

- **Cuadrícula:** reconocimiento visual rápido.
- **Lista:** lectura ágil de nombre, SKU, categoría y existencias.
- **Detalles:** comparación de más atributos en columnas.
- **Compacta:** máxima densidad para inventarios extensos.

La categoría activa, el texto de búsqueda y el orden forman parte de la URL para permitir regresar a la misma vista.

## Tratamiento de imágenes

- La miniatura utiliza una proporción fija de 4:3 y `object-fit: cover`.
- La ficha usa `object-fit: contain` dentro de un marco de altura estable.
- Se aceptan archivos locales o direcciones HTTPS.
- Un error de carga sustituye la imagen por un SVG local sin desplazar el contenido.
- Las dimensiones originales nunca determinan el tamaño de la tarjeta.

## Adaptación

En pantallas pequeñas, la navegación lateral se convierte en un panel desplegable, las tablas permiten desplazamiento horizontal y las acciones mantienen un área táctil mínima de 40 píxeles.

## Operación y trazabilidad

- Las alertas de vencimiento utilizan color solo como refuerzo; el estado siempre aparece escrito.
- La ficha de lote reúne existencia, vigencia, origen, ubicación, historial y control sanitario.
- Las recepciones y salidas tienen una vista de detalle independiente del formulario.
- Los borradores muestran acciones explícitas para confirmar o anular.
- El detalle de salida presenta los lotes asignados por FEFO para facilitar auditoría.
- Los destinatarios se muestran como fichas simples con estado, contacto, dirección y cantidad de despachos.
