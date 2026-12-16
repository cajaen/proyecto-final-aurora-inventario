# Bitácora de desarrollo asistido

Este registro cubre el desarrollo del 29 de noviembre al 1 de diciembre de 2026 y la verificación del 16 de diciembre. Aurora Inventario fue el nombre inicial de Mercadex.

## Dirección humana y coordinación de agentes

Según la información aportada por el responsable del proyecto el 16 de diciembre, el trabajo se realizó en un entorno local con Codex y Sonnet. El responsable identificó el modelo usado en Codex como «Sol 5.6». La dirección humana delimitó el alcance, eligió la interfaz clara y revisó los cambios. El inventario se centró en lotes y vencimientos, dejando fuera compras y facturación.

La [bitácora conservada en Git](https://github.com/cajaen/proyecto-final-aurora-inventario/blob/618098d381b83866396f8d21cc4f6eb2e4174666/specs/ai-development-log.md) documenta seis funciones. La conversación original no está disponible, por lo que se conserva la asignación por fase sin atribuir cada tarea a una herramienta concreta ni inferir el número de agentes independientes.

| Fase | Rol asistido | Trabajo y criterio de revisión | Commit |
|---|---|---|---|
| Descubrimiento | Analista y arquitecto | Organizar los seis módulos y definir las reglas transaccionales en Django. | `d556091` |
| Primer incremento | Implementador y revisor | Preparar el catálogo, la autenticación y los datos de prueba. Verificar el rechazo de saldos negativos. | `d556091` |
| Operaciones | Implementador y evaluador de pruebas | Confirmar entradas y comprobar que una salida rechazada conserva los saldos. | `7dbe946` |
| Administración y reportes | Desarrollador y revisor funcional | Revisar permisos, edición del catálogo, proveedores y exportación CSV. | `fe97ecc` |
| PDF y seguridad | Especialista de calidad y seguridad | Validar el PDF, los límites de imágenes y la configuración HTTPS. | `77489ba` |
| Despliegue | Ingeniero de plataforma y revisor operativo | Preparar Docker y PostgreSQL y verificar el servicio de salud y los archivos estáticos. | `f9c8165` |

## Cómo interpretar los commits

Hasta `3f4c47a`, el historial contiene 23 commits. Cinco llevan la marca `feat(agent)` y corresponden a las contribuciones identificadas en la tabla. Según el responsable del proyecto, los otros 18 pasaron por revisión humana, incluidas las integraciones. Esta convención identifica la revisión sin atribuir autoría exclusivamente humana ni presuponer que los cinco primeros carecieran de supervisión.

## 29 de noviembre de 2026

### 09:34 · Base funcional del inventario

- **Contexto:** se definió una aplicación web de inventario con seis módulos: acceso, catálogo, proveedores, entradas, salidas/ajustes y reportes.
- **Decisiones:** arquitectura monolítica modular con Django, interfaz exclusivamente clara, paleta azul y componentes con transparencia moderada.
- **Cambio:** autenticación por roles, catálogo con cuatro vistas, productos con imágenes, proveedores y estructura inicial de movimientos.
- **Evidencia:** commit `d556091`.
- **Validación:** migraciones iniciales, diagnóstico de Django y navegación autenticada.

### 09:40-10:10 · Incrementos mediante historias de usuario

- **Contexto:** el alcance se dividió en las historias HU-01 a HU-07 y se trabajó mediante ramas funcionales.
- **Cambios:** entradas y salidas controladas; administración de usuarios; proveedores; reportes CSV/PDF; permisos; configuración de seguridad y despliegue reproducible.
- **Evidencia:** issues `#1` a `#7`, pull requests `#8` a `#11` y commits `7dbe946`, `fe97ecc`, `77489ba` y `f9c8165`.
- **Validación:** pruebas automatizadas, recopilación de archivos estáticos y flujo de integración continua.

### 14:44 · Reorientación del producto a Mercadex

- **Contexto:** se precisó que la empresa distribuye mercancía y necesitaba conocer existencias y vigencia de artículos perecederos. Se descartaron compras, facturación y comercio electrónico.
- **Decisiones:** el lote pasó a ser la unidad de trazabilidad; las salidas utilizarían FEFO y los estados sanitarios impedirían despachar mercancía no apta.
- **Cambios:** identidad Mercadex, fechas de producción y vencimiento, condiciones de almacenamiento, vigencia mínima, existencias por lote y estados disponible, cuarentena, bloqueado y retirado.
- **Evidencia:** commits `4f07cb4` y `e2606b7`.
- **Validación:** migración compatible con saldos existentes y pruebas de exclusión de lotes vencidos o retenidos.

### 16:11 · Cierre de los flujos operativos

- **Cambios:** destinatarios y sucursales, detalles de recepciones y despachos, confirmación o anulación de borradores, asignaciones FEFO visibles y edición segura de perfiles.
- **Limpieza:** se retiraron nombres, configuraciones y archivos sin uso de la versión anterior.
- **Evidencia:** commits `d737ba4` y `a2de3a6`.
- **Validación:** suite automatizada, exportaciones, permisos por rol y comprobación de migraciones.

### 16:35-20:11 · Inicio local y revisión visual

- **Incidencia:** el navegador podía abrirse antes de que el servidor estuviera listo y Python 3.14 presentaba bloqueos en el servidor multihilo local.
- **Cambios:** espera activa del servidor, ejecución de un solo hilo, mensajes de diagnóstico y correcciones de formularios, casillas, etiquetas en español y componentes desbordados.
- **Evidencia:** commits `6e3b620` y `e7c2acb`.
- **Validación:** respuestas HTTP locales correctas y recorrido visual de las pantallas principales.

### 21:10 · Catálogo visual y categorías jerárquicas

- **Cambios:** imágenes locales uniformes para los 18 productos, recorte estable, categorías principales con subcategorías y filtrado del contenido descendiente.
- **Evidencia:** commit `6182837`.
- **Validación:** carga local sin enlaces rotos y verificación de las cuatro vistas del catálogo.

### 21:56 · Unidades enteras y corrección del árbol

- **Incidencia:** existencias mostradas con decimales y nombres de categoría concatenados.
- **Cambios:** cantidades enteras en mínimos, lotes, entradas, salidas, asignaciones y ajustes; migración de datos; carpetas principales y subcarpetas visualmente separadas.
- **Evidencia:** commit `bdd5876`.
- **Validación:** 38 pruebas aprobadas, ausencia de migraciones pendientes y comprobación del HTML renderizado.

### 22:09 · Eliminación de instancias duplicadas

- **Incidencia:** varios procesos antiguos atendían simultáneamente el puerto `8001`, por lo que el navegador recibía versiones diferentes de la aplicación.
- **Cambios:** el iniciador cierra instancias anteriores, mantiene la recarga automática y levanta una sola copia actualizada.
- **Evidencia:** commit `00041bb`.
- **Validación:** un único proceso escuchando en `8001`, estilos actuales, categorías separadas y cantidades sin decimales.

### 22:30 · Referencia geográfica de destinatarios

- **Contexto:** la ficha de entrega disponía de dirección textual, pero carecía de una referencia visual.
- **Cambios:** mapa integrado en la ficha del destinatario, enlace para abrir la dirección en Google Maps, estado vacío y diseño adaptable.
- **Evidencia:** issue `#12`, rama `feat/hu-13-mapa-destinatarios` y commit `3de69b7`.
- **Validación:** 14 pruebas del módulo de movimientos aprobadas y diagnóstico de Django sin incidencias.

## 1 de diciembre de 2026 · Integración final

El cambio `d2903a1` ajustó el mapa y el arranque sin privilegios. Los commits `dca4107` y `119b10e` consolidaron la documentación y enlazaron la evidencia. El [PR #13](https://github.com/cajaen/proyecto-final-aurora-inventario/pull/13) se integró en `main` mediante `3f4c47a`. GitHub Actions completó correctamente la ejecución 19.

## 16 de diciembre de 2026 · Verificación local

En la revisión de `3f4c47a` se aprobaron las 39 pruebas automatizadas. Django no detectó errores ni migraciones pendientes. Con el cliente de pruebas de Django se verificaron ambas cuentas de demostración, el acceso a los módulos principales y las exportaciones PDF y CSV.

### Revisión documental con Codex

Se contrastaron las 16 guías de laboratorio y los dos proyectos con el repositorio. Codex recuperó los roles históricos, organizó el README y preparó un [control de enlaces y cobertura documental](../skills/revisar-mercadex/verificar.py). La [matriz](../docs/course-alignment.md) identifica los conceptos comprobados y los que solo cuentan con evidencia parcial o ausente.

## Resultado acumulado

Mercadex terminó como un sistema de inventario trazable para una distribuidora: registra mercancía por producto, lote y ubicación; controla vigencia y estados sanitarios; asigna salidas mediante FEFO; conserva responsables y destinatarios; y produce reportes verificables. La validación combinó revisión humana, pruebas automatizadas, comprobaciones de migración, diagnóstico del framework y recorridos visuales.
