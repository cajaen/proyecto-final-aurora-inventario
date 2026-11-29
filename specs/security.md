# Seguridad y control de acceso

## Autenticación y roles

- Toda pantalla operativa requiere sesión iniciada.
- Los roles definidos son administrador, encargado, operador y auditor.
- El administrador mantiene configuración y usuarios.
- El encargado supervisa catálogo, proveedores y documentos.
- El operador prepara entradas, salidas y ajustes.
- El auditor dispone de consulta y reportes sin modificación de existencias.

La matriz de permisos se aplicará tanto en la interfaz como en el servidor; ocultar un botón nunca sustituye la autorización de la operación.

## Controles

- Protección CSRF en formularios.
- Contraseñas almacenadas con el mecanismo de hash de Django.
- Clave secreta, modo de depuración y hosts permitidos configurables por entorno.
- Actualizaciones de inventario dentro de transacciones atómicas y con bloqueo de filas.
- Rechazo de existencias negativas.
- Auditoría de cambios relevantes y libro de movimientos inmutable.
- Restricción de tipo y tamaño de archivos en la etapa de endurecimiento previa al despliegue.

## Datos de demostración

Las credenciales incluidas en la carga inicial son únicamente locales. Un despliegue debe desactivar esas cuentas o exigir el cambio inmediato de contraseña.
