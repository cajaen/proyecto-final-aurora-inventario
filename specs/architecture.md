# Arquitectura

## Decisión

Se utiliza un monolito modular con Django. Esta estructura permite entregar una aplicación completa, mantener límites claros entre módulos y reducir la complejidad operativa de varios servicios.

```mermaid
flowchart LR
    UI[Plantillas Django y JavaScript] --> Views[Vistas y formularios]
    Views --> Services[Servicios transaccionales]
    Services --> Models[Modelos Django]
    Models --> DB[(PostgreSQL o SQLite)]
    CI[GitHub Actions] --> Tests[Pruebas automatizadas]
    Tests --> Services
```

## Módulos

- `accounts`: roles y auditoría.
- `inventory`: catálogo, imágenes, ubicaciones y existencias.
- `suppliers`: proveedores y relaciones comerciales.
- `movements`: documentos y libro de inventario.
- `reports`: consultas agregadas y exportaciones futuras.

La actualización de existencias se concentra en servicios atómicos. Las vistas no modifican cantidades directamente.
