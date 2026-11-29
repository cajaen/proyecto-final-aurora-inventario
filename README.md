# Aurora Inventario

Sistema web de inventario para administrar productos, categorías, proveedores, entradas, salidas, ajustes y reportes. La interfaz utiliza una apariencia clara inspirada en aplicaciones de productividad de Apple y ofrece vistas de cuadrícula, lista, detalles y modo compacto.

## Funciones disponibles

- Acceso mediante usuarios y roles.
- Panel con indicadores y actividad reciente.
- Catálogo con búsqueda, categorías y cuatro modos de visualización.
- Productos con archivo de imagen, URL externa, galería y marcador visual de respaldo.
- Proveedores y asociación de productos.
- Entradas, salidas y ajustes con registro inmutable de movimientos.
- Control transaccional para impedir existencias negativas.
- Reportes filtrables de valorización, inventario bajo y movimientos, con exportación CSV y PDF.
- Panel administrativo de Django.

## Inicio rápido

En Windows, haga doble clic en `INICIAR_AURORA.bat`. El iniciador prepara el entorno cuando sea necesario, actualiza la base de datos, abre el navegador y ejecuta el servidor.

También puede iniciarse manualmente:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py seed_demo
.\.venv\Scripts\python manage.py runserver
```

Abrir `http://127.0.0.1:8000/`.

### Usuarios de demostración

| Perfil | Usuario | Contraseña |
|---|---|---|
| Administrador | `admin_user` | `admin1234` |
| Encargado | `cajaen` | `carlos1234` |

Estas credenciales son exclusivamente para el entorno académico local y deben cambiarse antes de publicar el sistema.

## Pruebas

```powershell
.\.venv\Scripts\python -m pytest
```

Las pruebas cubren autenticación, vistas del catálogo, imágenes, existencias, permisos operativos y confirmación segura de entradas y salidas.

## Despliegue

El repositorio incluye Docker, PostgreSQL, Gunicorn, WhiteNoise, verificación de salud y un Blueprint de Render. Consulte la [guía de despliegue](docs/deployment.md) para publicar el sistema sin almacenar secretos.

## Estructura

```text
accounts/     usuarios, roles y auditoría
inventory/    categorías, productos, imágenes y existencias
suppliers/    proveedores y productos suministrados
movements/    entradas, salidas, ajustes y libro de movimientos
reports/      reportes y métricas
specs/        especificaciones funcionales y técnicas
docs/         backlog e historial de decisiones
```

Las especificaciones incluyen resultado esperado, arquitectura, reglas de negocio, modelo de datos, contratos de aplicación, seguridad, experiencia visual, pruebas, criterios de aceptación y bitácora de desarrollo asistido.

## Interfaz e imágenes

La aplicación solo ofrece apariencia clara. Las miniaturas usan contenedores de proporción fija y una imagen SVG local cuando la fuente no está disponible. Las vistas de cuadrícula recortan de forma uniforme; la galería de detalle conserva la imagen completa dentro de un marco estable.

## Estado

El catálogo, los usuarios, proveedores, operaciones y reportes están implementados. El proyecto dispone de inicio local por doble clic y despliegue reproducible mediante Docker o Render con PostgreSQL.
