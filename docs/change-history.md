# Historial de cambios

## 1.0.0 · 29 de noviembre de 2026

- Contenedor de producción ejecutado como usuario sin privilegios.
- PostgreSQL configurable mediante `DATABASE_URL`.
- Gunicorn y WhiteNoise para servidor y archivos estáticos.
- Docker Compose con volúmenes persistentes.
- Blueprint de Render con base de datos y secretos administrados.
- Verificación de salud que comprueba la conexión a la base.
- Creación idempotente y segura del administrador inicial.
- Integración continua ampliada con archivos estáticos y diagnóstico de despliegue.

## 0.4.0 · 29 de noviembre de 2026

- Reporte PDF multipágina con existencias, movimientos, filtros y valorización.
- Límite de 5 MB para imágenes cargadas.
- Cookies seguras, protección contra marcos y cabeceras de contenido configuradas por entorno.
- Archivo de referencia para variables de publicación.
- Diagnóstico de despliegue y 20 pruebas automatizadas.

## 0.3.0 · 29 de noviembre de 2026

- Iniciador de Windows mediante doble clic.
- Creación de usuarios con roles desde la aplicación.
- Edición y desactivación segura de productos.
- Administración visual de categorías.
- Creación, edición y detalle de proveedores con productos asociados.
- Reportes filtrables y exportación CSV con codificación compatible con Excel.
- Pruebas de permisos, gestión y exportaciones.

## 0.2.0 · 29 de noviembre de 2026

- Formularios de entrada y salida con múltiples productos.
- Guardado como borrador o confirmación inmediata.
- Ajustes positivos y negativos con motivo obligatorio.
- Restricción de operaciones para el rol auditor.
- Mensajes de resultado y navegación operativa.
- Pruebas de formularios, permisos e inventario insuficiente.

## 0.1.0 · 29 de noviembre de 2026

- Estructura modular de Django.
- Autenticación y perfiles de rol.
- Modelos de catálogo, proveedores, existencias y movimientos.
- Servicios transaccionales de entrada, salida y ajuste.
- Interfaz blanca con paleta azul, glasmorfismo y navegación adaptable.
- Cuatro vistas del catálogo y galería de imágenes estable.
- Datos variados de demostración y pruebas automatizadas iniciales.
