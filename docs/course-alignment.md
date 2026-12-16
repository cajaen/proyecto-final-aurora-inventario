# Del laboratorio al proyecto final

Las 16 guías de Tópicos Especiales II y los dos proyectos previos sirven de referencia para evaluar el proceso de desarrollo de Mercadex. **Directa** indica que se puede comprobar la práctica central. **Parcial** identifica el concepto aplicado y la parte que queda fuera de la evidencia. **Sin evidencia** indica que no se acredita esa modalidad. La clasificación se refiere al concepto, no al cumplimiento de cada ejercicio original.

| Guía | Práctica estudiada | Aplicación y evidencia en Mercadex |
|---|---|---|
| Lab 1 | Autocompletado y evaluación de sugerencias | **Parcial.** La [bitácora](../specs/ai-development-log.md) identifica propuestas y decisiones humanas. Se desconoce si se usó autocompletado. |
| Lab 2 | Iteración mediante chat | **Parcial.** Las correcciones de arranque y formularios siguen el ciclo de probar y ajustar. El [historial](change-history.md) documenta los resultados, aunque el chat original se perdió. |
| Lab 3 | Edición de varios archivos con revisión humana | **Parcial.** El cambio `d2903a1` modificó el iniciador, la plantilla y los estilos. Hay revisión humana declarada y [pruebas](../specs/testing.md). No se identifica una extensión de editor. |
| Lab 4 | Creación con Web Builder y vista previa | **Parcial.** Se revisaron y ajustaron las cuatro vistas del [catálogo](../specs/ux-ui.md). No consta el uso de Web Builder. |
| Lab 5 | Inferencia privada sin conexión | **Sin evidencia.** El entorno local de Django y SQLite no acredita la ejecución de un modelo sin conexión. |
| Lab 6 | Recuperación con embeddings y generación fundamentada | **Sin evidencia.** La consulta de inventario usa datos relacionales. El producto no incluye un flujo RAG. |
| Lab 7 | Servidor MCP con herramientas, recursos y prompts | **Sin evidencia.** Las [integraciones](../specs/integrations-tools.md) del producto no exponen un servidor MCP. |
| Lab 8 | Agente que usa herramientas y evalúa resultados | **Parcial.** En la revisión se inspeccionaron archivos y se ejecutaron pruebas con Codex. El sistema de inventario no implementa un agente autónomo propio. |
| Lab 9 | Skill reutilizable con verificación automática | **Directa.** El [procedimiento de revisión](../skills/revisar-mercadex/SKILL.md) incorpora instrucciones, criterios de cierre y un [verificador](../skills/revisar-mercadex/verificar.py) ejecutable. |
| Lab 10 | Agente de desarrollo en un repositorio local | **Directa.** Codex examinó el historial, recuperó roles, actualizó documentación y ejecutó controles desde la terminal. Véase la [bitácora](../specs/ai-development-log.md). |
| Lab 11 | Inyección de instrucciones y controles por capas | **Parcial.** El [procedimiento de revisión](../skills/revisar-mercadex/SKILL.md) separa el contenido de los archivos de las instrucciones autorizadas. No se evaluó un chatbot en Mercadex. |
| Lab 12 | Agente remoto y revisión de cambios | **Parcial.** El [PR 13](https://github.com/cajaen/proyecto-final-aurora-inventario/pull/13) y [GitHub Actions](../.github/workflows/ci.yml) acreditan la integración y las pruebas. No acreditan la delegación a un agente remoto. |
| Lab 13 | Desarrollo dirigido por especificaciones | **Directa.** La [regla de salida](../specs/business-rules.md) se concreta en [criterios de aceptación](../specs/acceptance-criteria.md), [servicios](../movements/services.py) y [pruebas](../movements/tests.py). |
| Lab 14 | Clasificación con LLM y enrutamiento en n8n | **Sin evidencia.** La asignación FEFO es determinista. No existe un flujo de clasificación con n8n. |
| Lab 15 | Decisiones tipadas y comparación de modelos | **Sin evidencia.** Las validaciones de Django no constituyen una evaluación comparativa de Jev y un LLM. |
| Lab 16 | Planificación, implementación y revisión con agentes | **Parcial.** El [flujo documentado](../specs/multi-agent-workflow.md) vincula funciones, ramas, PR y pruebas. No se conserva evidencia de tres instancias independientes ni de una especificación entregada mediante MCP. |
| Proyecto 1 | Ingeniería asistida por IA desde el escritorio | **Directa.** El [registro de desarrollo](../specs/ai-development-log.md) vincula trabajo local, revisión humana, commits y validación automatizada. |
| Proyecto 2 | Desarrollo orientado por resultados y especificaciones | **Directa.** El [problema de la distribuidora](../specs/outcome.md) se traduce en [historias](backlog.md) y criterios verificables de trazabilidad. Se aplica el método al inventario. |

## Ejemplo verificable

Para evitar un despacho de mercancía no apta, la historia HU-09 del backlog final exige asignar primero el lote válido de vencimiento más próximo. La función `confirm_exit` de [movements/services.py](../movements/services.py) aplica la operación en una transacción. En [movements/tests.py](../movements/tests.py), las pruebas comprueban el orden de asignación, la exclusión de lotes vencidos o en cuarentena y la conservación del saldo si falla la salida.

Los números del backlog final describen el alcance consolidado. Los números de issues y PR corresponden al historial de GitHub y pueden identificar trabajo distinto.

[Volver al README](../README.md)
