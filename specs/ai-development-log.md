# AI Development Log

## 29 de noviembre de 2026 · Descubrimiento y arquitectura

- Roles asistidos: analista, arquitecto y diseñador de experiencia.
- Decisiones humanas: aplicación web clara, paleta azul tipo Apple, sin modo oscuro y sin módulo de compras.
- Resultado: monolito modular Django con catálogo, proveedores, operaciones y reportes.

## 29 de noviembre de 2026 · Primer incremento

- Roles asistidos: implementador y revisor.
- Resultado: autenticación, catálogo con cuatro vistas, proveedores, movimientos, datos demostrativos e inicio local.
- Revisión humana: se solicitaron imágenes estables, iconos Lucide, formularios sin recortes y español consistente.

## 29 de noviembre de 2026 · Operaciones y calidad

- Roles asistidos: desarrollador, evaluador de pruebas y especialista de seguridad.
- Resultado: borradores, confirmaciones atómicas, ajustes, permisos, CSV, PDF, Docker, PostgreSQL y Render.
- Controles: rechazo de saldos negativos, auditoría y pruebas automatizadas.

## 29 de noviembre de 2026 · Reorientación a Mercadex

- Contexto humano: distribuidor de mercancía sin control fiable de existencias ni vigencia de perecederos.
- Decisión: conservar el inventario existente y añadir trazabilidad por lote, no órdenes de compra.
- Resultado: marca Mercadex, lotes, vencimiento, almacenamiento, cuarentena, bloqueo, retiro y alertas.
- Regla implementada: FEFO para elegir automáticamente el lote válido con vencimiento más cercano.
- Evidencia: migración compatible, datos demostrativos y pruebas de lotes vencidos y retenidos.

## 29 de noviembre de 2026 · Cierre funcional

- Roles asistidos: revisor de producto, implementador y auditor documental.
- Resultado: gestión visual del estado de lote, destinatarios, detalle de recepciones y despachos, confirmación/anulación desde el detalle y edición segura de perfiles.
- Limpieza: identidad anterior retirada de configuración, archivos generados eliminados y especificaciones reconciliadas con la aplicación final.
- Verificación: diagnóstico Django, migraciones, exportaciones y suite automatizada.
