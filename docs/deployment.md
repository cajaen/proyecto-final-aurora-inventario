# Despliegue de Aurora Inventario

## Alternativa recomendada: Render Blueprint

El archivo `render.yaml` describe un servicio web en contenedor y una base PostgreSQL. Para publicarlo:

1. Conectar el repositorio de GitHub a Render.
2. Crear un nuevo Blueprint seleccionando este repositorio.
3. Confirmar los recursos propuestos por `render.yaml`.
4. Introducir una contraseña fuerte en `DJANGO_ADMIN_PASSWORD` y el correo administrativo.
5. Esperar a que `/health/` aparezca como saludable.
6. Ingresar con `admin_user` y la contraseña definida en Render.

La clave interna de Django se genera automáticamente. La contraseña administrativa no se almacena en Git ni se reemplaza durante despliegues posteriores.

### Imágenes en el plan gratuito

El sistema admite enlaces externos y archivos cargados. El disco del servicio gratuito es efímero, por lo que para una demostración gratuita deben preferirse enlaces de imagen. Para conservar archivos subidos en producción se debe añadir un disco persistente o un almacenamiento de objetos compatible.

## Despliegue con Docker Compose

La configuración `compose.production.yml` crea PostgreSQL, el servicio web y volúmenes persistentes para la base y las imágenes.

```powershell
docker compose -f compose.production.yml up --build
```

Después se abre `http://127.0.0.1:8000/`. Las credenciales incluidas en Compose son únicamente para una instalación local aislada y deben reemplazarse antes de exponer el servicio en Internet.

Para detenerlo:

```powershell
docker compose -f compose.production.yml down
```

Los volúmenes no se eliminan con ese comando, por lo que los datos permanecen disponibles.

## Proceso de arranque

El contenedor ejecuta, en orden:

1. Migraciones pendientes.
2. Recolección y compresión de archivos estáticos.
3. Creación idempotente del administrador inicial, si se proporcionaron credenciales.
4. Inicio de Gunicorn en el puerto asignado por la plataforma.

El endpoint `/health/` consulta la base de datos y devuelve HTTP 200 únicamente cuando la aplicación puede operar.

## Variables importantes

| Variable | Propósito |
|---|---|
| `DATABASE_URL` | Conexión PostgreSQL |
| `DJANGO_SECRET_KEY` | Firma criptográfica del sistema |
| `DJANGO_ALLOWED_HOSTS` | Dominios aceptados |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Orígenes HTTPS autorizados |
| `DJANGO_ADMIN_PASSWORD` | Contraseña inicial, solo durante la primera creación |
| `DJANGO_HSTS_SECONDS` | Duración de la política HTTPS |
| `WEB_CONCURRENCY` | Cantidad de procesos Gunicorn |

Nunca se deben copiar credenciales reales al repositorio. `.env.example` documenta los nombres sin contener secretos utilizables.
