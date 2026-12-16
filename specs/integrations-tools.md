# Integraciones y herramientas

## IA en el desarrollo

El responsable del proyecto utilizó Codex y Sonnet para coordinar el trabajo local y registró «Sol 5.6» como nombre del modelo en Codex. La [distribución de funciones](multi-agent-workflow.md) se reconstruyó a partir de Git. La edición del repositorio, las migraciones, la carga de datos y las pruebas se realizaron en el equipo local.

Los documentos Markdown definen el resultado esperado, las reglas y la aceptación. La [skill de revisión](../skills/revisar-mercadex/SKILL.md) reúne las comprobaciones de entrega. Durante la revisión final, Codex utilizó el conector MCP de archivos para consultar la guía del profesor. Esta integración corresponde a la revisión documental. En la aplicación, Django aplica las reglas de vigencia, disponibilidad y FEFO sin llamar a un modelo generativo.

## Elementos conocidos del problema

La solución requiere una aplicación web autenticada, una fuente persistente de datos, reglas transaccionales, manejo de imágenes, reportes descargables, referencia geográfica de destinatarios y un proceso reproducible de validación y despliegue.

## Herramientas utilizadas

| Elemento | Herramienta | Uso dentro de Mercadex |
|---|---|---|
| Aplicación web | Django 6.1 | Vistas, formularios, autenticación, permisos, ORM y administración. |
| Interfaz | HTML, CSS y JavaScript | Diseño adaptable, cuatro vistas del catálogo y formularios operativos. |
| Iconografía | Lucide | Iconos consistentes sin imágenes decorativas generadas. |
| Base local | SQLite | Demostración académica e inicio rápido por doble clic. |
| Base desplegada | PostgreSQL | Persistencia multiusuario mediante Docker o Render. |
| Imágenes | Pillow y almacenamiento local/media | Carga, validación y presentación uniforme de productos. |
| Reportes | ReportLab y CSV nativo | Exportación de inventario y movimientos filtrados. |
| Mapa | Google Maps embebido y Maps URL | Referencia visual y apertura de la dirección del destinatario. |
| Pruebas | Django TestCase, pytest y pytest-django | Validación de modelos, permisos, FEFO, transacciones, vistas y exportaciones. |
| Control de versiones | Git y GitHub | Branches, issues, commits, pull requests e historial verificable. |
| Integración continua | GitHub Actions | Diagnóstico, migraciones, pruebas, archivos estáticos y construcción Docker. |
| Ejecución local | Entorno virtual e `INICIAR_MERCADEX.bat` | Preparación, migración, datos demostrativos e inicio en Windows. |
| Despliegue | Docker, Gunicorn, WhiteNoise y Render | Ejecución reproducible con configuración por variables de entorno. |

## Integraciones externas

### Google Maps

La ficha del destinatario utiliza su dirección para mostrar un mapa de referencia. La aplicación también genera un enlace de búsqueda que abre la ubicación en Google Maps. No se almacenan claves privadas en el repositorio.

### GitHub Actions

Cada pull request ejecuta comprobaciones del framework, detección de migraciones pendientes, pruebas automatizadas, recopilación de estáticos, revisión de configuración de producción y construcción de la imagen Docker.

### PostgreSQL y Render

La aplicación conserva SQLite para la demostración local y cambia a PostgreSQL mediante `DATABASE_URL` al desplegarse. Render recibe la imagen Docker, verifica `/health/` y administra las variables sensibles fuera del código.

## Diagrama de arquitectura

![Arquitectura de alto nivel de Mercadex](../docs/architecture-high-level.svg)

El archivo editable para diagrams.net se encuentra en [`docs/architecture-high-level.drawio`](../docs/architecture-high-level.drawio).
