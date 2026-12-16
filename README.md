# Mercadex · Inventario por lotes y vencimientos

**Proyecto final de Tópicos Especiales II · UTP · FISC · 1GS-241 · II semestre de 2026**

Carlos Jaén · Prof. Regis Rivera · [Repositorio en GitHub](https://github.com/cajaen/proyecto-final-aurora-inventario)

Una distribuidora necesita saber cuántas unidades puede despachar, dónde están y cuándo vencen. Mercadex registra cada recepción por lote y ubicación. Al confirmar una salida, aplica **FEFO** (primero vence, primero sale) entre los lotes aptos. Si el saldo disponible es insuficiente, conserva el borrador y las existencias.

[Inicio rápido](#inicio-rápido) · [Arquitectura](#arquitectura) · [Desarrollo con IA](#desarrollo-con-ia) · [Pruebas](#pruebas) · [Despliegue](#despliegue)

## Guía de entregables

Para seguir un caso de principio a fin, revise la [regla de despacho](specs/business-rules.md), su implementación en [confirm_exit](movements/services.py) y las [pruebas de FEFO](movements/tests.py).

| Qué revisar | Evidencia |
|---|---|
| Problema, alcance y resultado esperado | [Outcome](specs/outcome.md) · [Backlog final](docs/backlog.md) |
| Conceptos del semestre | [Aplicación práctica de los laboratorios y proyectos](docs/course-alignment.md) |
| Coordinación y control de calidad | [Flujo de trabajo con agentes](specs/multi-agent-workflow.md) · [Procedimiento reutilizable de revisión](skills/revisar-mercadex/SKILL.md) |
| Ramas e historias de usuario | [Ramas](https://github.com/cajaen/proyecto-final-aurora-inventario/branches) · [Issues cerrados](https://github.com/cajaen/proyecto-final-aurora-inventario/issues?q=is%3Aissue%20is%3Aclosed) |
| Contribuciones y revisión humana | [Historial de commits](https://github.com/cajaen/proyecto-final-aurora-inventario/commits/main/) · [Convención de atribución](specs/ai-development-log.md#cómo-interpretar-los-commits) |
| Integración de cambios | [Pull requests cerrados](https://github.com/cajaen/proyecto-final-aurora-inventario/pulls?q=is%3Apr%20is%3Aclosed) · [Historial de cambios](docs/change-history.md) |
| Trabajo con agentes y decisiones humanas | [AI Development Log](specs/ai-development-log.md) · [Roles por fase](specs/ai-development-log.md#dirección-humana-y-coordinación-de-agentes) |
| Diseño técnico | [Arquitectura](specs/architecture.md) · [Diagrama final](docs/architecture-high-level.svg) · [Modelo de datos](specs/data-model.md) |
| Comportamiento esperado | [Reglas de negocio](specs/business-rules.md) · [Contratos de aplicación](specs/api.md) · [Criterios de aceptación](specs/acceptance-criteria.md) |
| Interfaz y configuración | [UX/UI](specs/ux-ui.md) · [Seguridad](specs/security.md) · [Integraciones y herramientas](specs/integrations-tools.md) |
| Pruebas unitarias | [Modelos de inventario](inventory/tests.py) · [Permisos y perfiles](accounts/tests.py) |
| Pruebas automatizadas | [Estrategia](specs/testing.md) · [Pruebas de movimientos](movements/tests.py) · [GitHub Actions](https://github.com/cajaen/proyecto-final-aurora-inventario/actions) · [Flujo de CI](.github/workflows/ci.yml) |
| Ejecución y despliegue | [Iniciador para Windows](INICIAR_MERCADEX.bat) · [Guía de despliegue](docs/deployment.md) |

**Ejemplo de trazabilidad.** La [solicitud de un mapa para destinatarios](https://github.com/cajaen/proyecto-final-aurora-inventario/issues/12) se desarrolló en la rama `feat/hu-13-mapa-destinatarios`. El [PR #13](https://github.com/cajaen/proyecto-final-aurora-inventario/pull/13) integró el cambio en [`3f4c47a`](https://github.com/cajaen/proyecto-final-aurora-inventario/commit/3f4c47a2eea22a227a4656224ee0021df1cb0778). La prueba `test_recipient_detail_shows_delivery_map_for_registered_address` comprueba que la ficha incluya el mapa cuando hay una dirección registrada.

## Desarrollo con IA

El trabajo se realizó en un entorno local con Codex y Sonnet. El modelo indicado para Codex fue «Sol 5.6». La dirección humana estableció el alcance, evaluó las propuestas y revisó los cambios. La [bitácora](specs/ai-development-log.md) relaciona seis roles con sus tareas, decisiones y commits, desde el análisis hasta el despliegue.

En los 23 commits hasta `3f4c47a`, cinco llevan la marca `feat(agent)`. Los otros 18 pasaron por revisión humana según el responsable del proyecto. La revisión humana puede incluir código asistido por IA.

**Evolución del nombre.** El repositorio conserva el nombre inicial Aurora Inventario. El producto pasó a llamarse Mercadex al incorporar el control de perecederos, lotes y vencimientos.

## Arquitectura

El navegador accede a las vistas de Django. Los módulos comparten una base de datos y registran los movimientos mediante transacciones. La demostración local utiliza SQLite y el despliegue admite PostgreSQL.

![Arquitectura final de Mercadex](docs/architecture-high-level.svg)

[Diagrama editable en diagrams.net](docs/architecture-high-level.drawio) · [Decisiones de arquitectura](specs/architecture.md)

## Inicio rápido

Se verificó con Python 3.14. La primera instalación requiere conexión para descargar las dependencias.

En Windows, con el lanzador de Python instalado, haga doble clic en `INICIAR_MERCADEX.bat`. El iniciador prepara el entorno cuando sea necesario, actualiza la base de datos, abre el navegador y ejecuta el servidor.

El iniciador carga los datos de demostración solo cuando la base local aún no existe. Para una instalación manual nueva, ejecute lo siguiente desde la raíz del repositorio.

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

<details>
<summary>Ver todas las funciones disponibles</summary>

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

</details>

## Recorrido funcional

1. Abra **Productos** y consulte las unidades disponibles de un producto perecedero.
2. En **Lotes**, revise las fechas de vencimiento y los estados sanitarios.
3. En **Movimientos**, consulte una salida confirmada y revise el destinatario, los lotes asignados y las cantidades.
4. En **Reportes**, exporte el inventario en PDF o los movimientos en CSV.

El mapa de destinatarios utiliza Google Maps y requiere conexión. El alcance del sistema excluye compras y facturación.

## Pruebas

Para revisar la documentación antes de entregar, ejecute `python skills/revisar-mercadex/verificar.py` desde la raíz del proyecto. El control comprueba los enlaces internos, la presencia de los entregables y las referencias a GitHub. El resultado de las pruebas y las integraciones se consulta por separado en GitHub Actions.

El 16 de diciembre de 2026, la versión `3f4c47a` superó **39 pruebas** y las comprobaciones de Django. Para repetir la verificación local, ejecute los siguientes comandos.

```powershell
.\.venv\Scripts\python manage.py check
.\.venv\Scripts\python manage.py makemigrations --check --dry-run
.\.venv\Scripts\python -m pytest
```

Las pruebas cubren autenticación, perfiles, catálogo, imágenes, destinatarios, lotes, FEFO, vencimientos, permisos, documentos, reportes y confirmación transaccional.

[Cuentas](accounts/tests.py) · [Inventario](inventory/tests.py) · [Proveedores](suppliers/tests.py) · [Movimientos y FEFO](movements/tests.py) · [Reportes](reports/tests.py) · [Configuración](config/tests.py)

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
