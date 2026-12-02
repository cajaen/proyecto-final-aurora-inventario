# Mercadex · Sistema de Inventario de Mercancía

Sistema web para una empresa distribuidora que necesita conocer sus existencias y controlar la vigencia de mercancía perecedera. La aplicación registra productos por lote, ubicación y vencimiento; conserva su trazabilidad desde la recepción hasta la salida y utiliza una interfaz clara inspirada en aplicaciones de productividad de Apple.

## Funciones disponibles

- Acceso mediante usuarios y roles administrables, con activación y desactivación segura.
- Panel con inventario bajo, lotes próximos a vencer, vencidos, en cuarentena y actividad reciente.
- Catálogo con búsqueda, categorías y cuatro modos de visualización.
- Productos con archivo de imagen, URL externa, galería y marcador visual de respaldo.
- Proveedores y asociación de productos.
- Recepciones con lote, producción, vencimiento y condición de aceptación.
- Salidas con asignación automática FEFO: primero vence, primero sale.
- Cuarentena, bloqueo y retiro de lotes para impedir su despacho.
- Trazabilidad por lote, producto, ubicación, destinatario y responsable.
- Gestión de clientes, sucursales y otros destinatarios de mercancía.
- Referencia geográfica de la dirección de entrega mediante un mapa integrado.
- Detalle de cada recepción y despacho, con confirmación o anulación de borradores.
- Identificación de los lotes y cantidades asignados a cada línea de salida.
- Salidas y ajustes con registro inmutable de movimientos.
- Control transaccional para impedir existencias negativas.
- Reportes filtrables de valorización, inventario bajo y movimientos, con exportación CSV y PDF.
- Panel administrativo de Django.

## Inicio rápido

En Windows, haga doble clic en `INICIAR_MERCADEX.bat`. El iniciador prepara el entorno cuando sea necesario, actualiza la base de datos, abre el navegador y ejecuta el servidor.

También puede iniciarse manualmente:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py seed_demo
.\.venv\Scripts\python manage.py runserver 127.0.0.1:8001 --nothreading
```

Abrir `http://127.0.0.1:8001/`.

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

Las pruebas cubren autenticación, perfiles, catálogo, imágenes, destinatarios, lotes, FEFO, vencimientos, permisos, documentos, reportes y confirmación transaccional.

## Despliegue

El repositorio incluye Docker, PostgreSQL, Gunicorn, WhiteNoise, verificación de salud y un Blueprint de Render. Consulte la [guía de despliegue](docs/deployment.md) para publicar el sistema sin almacenar secretos.

## Estructura

```text
accounts/     usuarios, roles y auditoría
inventory/    categorías, productos, imágenes, lotes, vigencia y existencias
suppliers/    proveedores y productos suministrados
movements/    recepciones, salidas FEFO, ajustes y trazabilidad
reports/      reportes y métricas
specs/        especificaciones funcionales y técnicas
docs/         backlog e historial de decisiones
```

Las especificaciones incluyen resultado esperado, arquitectura, reglas de negocio, modelo de datos, contratos de aplicación, seguridad, experiencia visual, pruebas, criterios de aceptación y bitácora de desarrollo asistido.

La definición del problema y outcome se encuentra en [`specs/outcome.md`](specs/outcome.md). Las integraciones, herramientas y el diagrama de arquitectura editable se documentan en [`specs/integrations-tools.md`](specs/integrations-tools.md).

## Interfaz e imágenes

La aplicación solo ofrece apariencia clara. Las miniaturas usan contenedores de proporción fija y una imagen SVG local cuando la fuente no está disponible. Las vistas de cuadrícula recortan de forma uniforme; la galería de detalle conserva la imagen completa dentro de un marco estable.

## Estado

El producto funcional está completo: catálogo, usuarios, proveedores, destinatarios, lotes, vigencia, operaciones, trazabilidad y reportes. No incluye compras ni facturación. El proyecto dispone de inicio local por doble clic y despliegue reproducible mediante Docker o Render con PostgreSQL.
