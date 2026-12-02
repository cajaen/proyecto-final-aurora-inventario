# Bitácora de desarrollo asistido

Este registro resume la evolución comprobable de Mercadex durante el 29 de noviembre de 2026. Cada entrada documenta el contexto recibido, la decisión adoptada, el cambio incorporado y la verificación realizada.

## 09:34 · Base funcional del inventario

- **Contexto:** se definió una aplicación web de inventario con seis módulos: acceso, catálogo, proveedores, entradas, salidas/ajustes y reportes.
- **Decisiones:** arquitectura monolítica modular con Django, interfaz exclusivamente clara, paleta azul y componentes con transparencia moderada.
- **Cambio:** autenticación por roles, catálogo con cuatro vistas, productos con imágenes, proveedores y estructura inicial de movimientos.
- **Evidencia:** commit `d556091`.
- **Validación:** migraciones iniciales, diagnóstico de Django y navegación autenticada.

## 09:40-10:10 · Incrementos mediante historias de usuario

- **Contexto:** el alcance se dividió en las historias HU-01 a HU-07 y se trabajó mediante ramas funcionales.
- **Cambios:** entradas y salidas controladas; administración de usuarios; proveedores; reportes CSV/PDF; permisos; configuración de seguridad y despliegue reproducible.
- **Evidencia:** issues `#1` a `#7`, pull requests `#8` a `#11` y commits `7dbe946`, `fe97ecc`, `77489ba` y `f9c8165`.
- **Validación:** pruebas automatizadas, recopilación de archivos estáticos y flujo de integración continua.

## 14:44 · Reorientación del producto a Mercadex

- **Contexto:** se precisó que la empresa distribuye mercancía y necesitaba conocer existencias y vigencia de artículos perecederos. Se descartaron compras, facturación y comercio electrónico.
- **Decisiones:** el lote pasó a ser la unidad de trazabilidad; las salidas utilizarían FEFO y los estados sanitarios impedirían despachar mercancía no apta.
- **Cambios:** identidad Mercadex, fechas de producción y vencimiento, condiciones de almacenamiento, vigencia mínima, existencias por lote y estados disponible, cuarentena, bloqueado y retirado.
- **Evidencia:** commits `4f07cb4` y `e2606b7`.
- **Validación:** migración compatible con saldos existentes y pruebas de exclusión de lotes vencidos o retenidos.

## 16:11 · Cierre de los flujos operativos

- **Cambios:** destinatarios y sucursales, detalles de recepciones y despachos, confirmación o anulación de borradores, asignaciones FEFO visibles y edición segura de perfiles.
- **Limpieza:** se retiraron nombres, configuraciones y archivos sin uso de la versión anterior.
- **Evidencia:** commits `d737ba4` y `a2de3a6`.
- **Validación:** suite automatizada, exportaciones, permisos por rol y comprobación de migraciones.

## 16:35-20:11 · Inicio local y revisión visual

- **Incidencia:** el navegador podía abrirse antes de que el servidor estuviera listo y Python 3.14 presentaba bloqueos en el servidor multihilo local.
- **Cambios:** espera activa del servidor, ejecución de un solo hilo, mensajes de diagnóstico y correcciones de formularios, casillas, etiquetas en español y componentes desbordados.
- **Evidencia:** commits `6e3b620` y `e7c2acb`.
- **Validación:** respuestas HTTP locales correctas y recorrido visual de las pantallas principales.

## 21:10 · Catálogo visual y categorías jerárquicas

- **Cambios:** imágenes locales uniformes para los 18 productos, recorte estable, categorías principales con subcategorías y filtrado del contenido descendiente.
- **Evidencia:** commit `6182837`.
- **Validación:** carga local sin enlaces rotos y verificación de las cuatro vistas del catálogo.

## 21:56 · Unidades enteras y corrección del árbol

- **Incidencia:** existencias mostradas con decimales y nombres de categoría concatenados.
- **Cambios:** cantidades enteras en mínimos, lotes, entradas, salidas, asignaciones y ajustes; migración de datos; carpetas principales y subcarpetas visualmente separadas.
- **Evidencia:** commit `bdd5876`.
- **Validación:** 38 pruebas aprobadas, ausencia de migraciones pendientes y comprobación del HTML renderizado.

## 22:09 · Eliminación de instancias duplicadas

- **Incidencia:** varios procesos antiguos atendían simultáneamente el puerto `8001`, por lo que el navegador recibía versiones diferentes de la aplicación.
- **Cambios:** el iniciador cierra instancias anteriores, mantiene la recarga automática y levanta una sola copia actualizada.
- **Evidencia:** commits `00041bb` y `d2903a1`.
- **Validación:** un único proceso escuchando en `8001`, estilos actuales, categorías separadas y cantidades sin decimales.

## 22:30 · Referencia geográfica de destinatarios

- **Contexto:** la ficha de entrega disponía de dirección textual, pero carecía de una referencia visual.
- **Cambios:** mapa integrado en la ficha del destinatario, enlace para abrir la dirección en Google Maps, estado vacío y diseño adaptable.
- **Evidencia:** issue `#12`, rama `feat/hu-13-mapa-destinatarios`, pull request `#13` y commits `3de69b7` y `d2903a1`.
- **Validación:** 14 pruebas del módulo de movimientos aprobadas y diagnóstico de Django sin incidencias.

## Resultado acumulado

Mercadex terminó como un sistema de inventario trazable para una distribuidora: registra mercancía por producto, lote y ubicación; controla vigencia y estados sanitarios; asigna salidas mediante FEFO; conserva responsables y destinatarios; y produce reportes verificables. La validación combinó revisión humana, pruebas automatizadas, comprobaciones de migración, diagnóstico del framework y recorridos visuales.
