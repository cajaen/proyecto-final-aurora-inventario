# AI Development Log

## 29 de noviembre de 2026 · Descubrimiento y arquitectura

- Rol asistido: analista y arquitecto.
- Objetivo: transformar los seis módulos solicitados en una arquitectura modular.
- Propuesta aceptada: Django, servicios transaccionales, catálogo con múltiples vistas y libro de movimientos.
- Decisión humana: mantener una aplicación clara, excluir modo oscuro y posponer la presentación.
- Evidencia: especificaciones de arquitectura, reglas y modelo de datos.

## 29 de noviembre de 2026 · Primer incremento

- Rol asistido: implementador y revisor.
- Objetivo: construir una base ejecutable con datos de demostración.
- Cambios aceptados: autenticación, catálogo, proveedores, movimientos, reportes iniciales y diseño claro con glasmorfismo controlado.
- Controles humanos: dependencias aisladas en entorno virtual, servicios atómicos y pruebas de inventario negativo.
- Pendientes declarados: formularios operativos completos, exportaciones, permisos detallados y despliegue.

## 29 de noviembre de 2026 · Operaciones de inventario

- Rol asistido: implementador y evaluador de pruebas.
- Historias relacionadas: HU-04 y HU-05.
- Propuesta aceptada: documentos con varias líneas, guardado en borrador y confirmación explícita.
- Salvaguardas: productos no repetidos, variación distinta de cero, transacciones atómicas y rechazo de saldo negativo.
- Validación: pruebas de entrada confirmada, salida rechazada sin cambios, acceso a formularios y restricción para auditor.

## 29 de noviembre de 2026 · Administración y reportes

- Rol asistido: desarrollador y revisor funcional.
- Historias relacionadas: HU-01, HU-02, HU-03 y HU-06.
- Cambios aceptados: usuarios con roles, mantenimiento de catálogo, proveedores asociados, filtros y CSV.
- Decisión de facilidad de uso: agregar un iniciador de doble clic que conserva los datos existentes.
- Validación: diagnóstico de Django, pruebas de permisos, edición, creación de proveedores y exportación.

## 29 de noviembre de 2026 · PDF y endurecimiento

- Rol asistido: especialista de calidad y seguridad.
- Historias relacionadas: finalización de HU-06 y avance de HU-07.
- Cambios aceptados: PDF generado en el servidor, límite de imágenes y controles configurables para HTTPS.
- Decisión humana pendiente: proveedor de alojamiento y base de datos definitiva.
- Validación: documento con firma PDF, revisión de despliegue y conjunto completo de pruebas.

## 29 de noviembre de 2026 · Despliegue reproducible

- Rol asistido: ingeniero de plataforma y revisor operativo.
- Historia relacionada: HU-07.
- Propuesta aceptada: contenedor Linux, PostgreSQL, Gunicorn, WhiteNoise y Blueprint de Render.
- Controles: proceso sin privilegios, secretos por entorno, diagnóstico de salud y volúmenes locales persistentes.
- Limitación documentada: los archivos subidos requieren almacenamiento persistente en un entorno público.
- Validación: pruebas de salud y administrador inicial, recolección estática, diagnóstico de producción y configuración de Compose.
