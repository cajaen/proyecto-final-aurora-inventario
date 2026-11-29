# Seguridad y control de acceso

## Roles

- **Administrador:** usuarios, roles y acceso completo.
- **Encargado:** catálogo, proveedores, destinatarios, lotes y operaciones.
- **Operador:** recepciones, salidas y ajustes.
- **Auditor:** consulta y reportes sin modificación de inventario.

Los clientes y sucursales se registran como destinatarios de mercancía, no como cuentas internas. El proyecto no incluye compras en línea ni un portal comercial.

Las restricciones se comprueban en el servidor. Ocultar un botón nunca sustituye la autorización.

## Controles

- Sesión obligatoria, protección CSRF y contraseñas con hash de Django.
- Cookies HTTP-only; HTTPS, HSTS y hosts confiables configurables por entorno.
- Clave secreta y credenciales fuera del repositorio.
- Transacciones atómicas y bloqueo de filas durante cambios de existencia.
- Exclusión de mercancía vencida, retenida o con vigencia insuficiente.
- Eventos de auditoría para usuarios, catálogo, proveedores, destinatarios, documentos y lotes.
- Documentos confirmados y movimientos no se eliminan.
- Imágenes limitadas a 5 MB y sustitución visual segura ante errores de carga.

Las cuentas de demostración son exclusivamente locales y deben reemplazarse antes de un despliegue real.
