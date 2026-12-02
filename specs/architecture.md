# Arquitectura final

![Diagrama de arquitectura de alto nivel](../docs/architecture-high-level.svg)

La fuente editable del diagrama está disponible en [`docs/architecture-high-level.drawio`](../docs/architecture-high-level.drawio) y puede abrirse directamente en diagrams.net.

## Decisión

Mercadex utiliza un monolito modular con Django. Esta estructura mantiene reglas transaccionales centralizadas, despliegue sencillo y separación clara entre acceso, catálogo, abastecimiento, operaciones y reportes.

```mermaid
flowchart LR
    Browser[Interfaz web clara] --> Views[Vistas y formularios]
    Views --> Permissions[Roles y permisos]
    Views --> Services[Servicios transaccionales]
    Services --> Inventory[Productos, lotes y existencias]
    Services --> Ledger[Movimientos y asignaciones FEFO]
    Inventory --> DB[(SQLite local o PostgreSQL)]
    Ledger --> DB
    Reports[Reportes PDF y CSV] --> Inventory
    Reports --> Ledger
    CI[GitHub Actions] --> Checks[Diagnóstico, migraciones y pruebas]
```

## Módulos

- `accounts`: autenticación, perfiles, roles y eventos de auditoría.
- `inventory`: categorías, productos, imágenes, ubicaciones, lotes, vigencia y existencias.
- `suppliers`: proveedores y productos suministrados.
- `movements`: destinatarios, recepciones, salidas FEFO, ajustes y libro de movimientos.
- `reports`: indicadores, filtros y exportaciones PDF/CSV sin duplicar datos.

## Regla de consistencia

Las vistas nunca alteran cantidades directamente. `confirm_entry`, `confirm_exit` y `apply_adjustment` ejecutan validaciones y bloqueos dentro de transacciones atómicas. Si una línea falla, todo el documento permanece sin cambios.

## Ejecución

- Desarrollo y demostración: SQLite y `INICIAR_MERCADEX.bat`.
- Producción reproducible: Docker, PostgreSQL, Gunicorn y WhiteNoise.
- Configuración sensible: variables de entorno, nunca valores reales en Git.
