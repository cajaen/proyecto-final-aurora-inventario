# Conceptos del semestre aplicados en Mercadex

El caso central es el despacho de mercancía perecedera. Antes de confirmar la salida, el sistema comprueba la vigencia y el estado de cada lote, ordena los lotes aptos por vencimiento y verifica que la cantidad disponible permita cubrir el pedido.

## Del requisito a la prueba

| Práctica del curso | Aplicación en Mercadex | Dónde revisarla |
|---|---|---|
| Evaluación humana de propuestas e iteración con IA · Labs 1 y 2 | La dirección eligió una interfaz clara y limitó el alcance a existencias y vigencia. Tras observar que el navegador se abría demasiado pronto, se ajustó el arranque para esperar al servidor. | [Bitácora](../specs/ai-development-log.md) y [script de inicio](../scripts/abrir_cuando_este_listo.ps1) |
| Cambios coordinados y revisión visual · Labs 3 y 4 | El cambio `d2903a1` ajustó la plantilla, los estilos y el inicio local. Las pruebas comprueban las cuatro vistas del catálogo y las categorías anidadas. | [Pruebas de inventario](../inventory/tests.py) y [diseño de interfaz](../specs/ux-ui.md) |
| Acceso a herramientas mediante MCP · Lab 7 | En la revisión de entrega se consultó la guía del profesor mediante el conector MCP de archivos y se contrastaron sus requisitos con el repositorio. | [Integraciones](../specs/integrations-tools.md) |
| Agente con herramientas y terminal local · Labs 8 y 10 | Codex inspeccionó el historial Git, recuperó los roles, modificó los documentos y ejecutó las comprobaciones de Django y pytest. | [Bitácora de revisión](../specs/ai-development-log.md) |
| Procedimiento reutilizable y tratamiento de entradas externas · Labs 9 y 11 | La skill separa instrucciones de datos externos. El verificador limita las lecturas al proyecto y comprueba los archivos antes de aceptar un enlace. | [Skill](../skills/revisar-mercadex/SKILL.md) y [verificador](../skills/revisar-mercadex/verificar.py) |
| Revisión de cambios mediante PR · Lab 12 | La historia del mapa de entrega pasó por una rama funcional, una integración y pruebas automatizadas. | [Issue 12](https://github.com/cajaen/proyecto-final-aurora-inventario/issues/12), [PR 13](https://github.com/cajaen/proyecto-final-aurora-inventario/pull/13) y [flujo de CI](../.github/workflows/ci.yml) |
| Desarrollo por especificaciones · Lab 13 y Proyecto 2 | La necesidad de evitar despachos inválidos se tradujo en criterios verificables sobre vencimiento, cuarentena y saldo. | [Resultado esperado](../specs/outcome.md), [reglas](../specs/business-rules.md) y [aceptación](../specs/acceptance-criteria.md) |
| Coordinación de agentes y dirección humana · Lab 16 y Proyecto 1 | El trabajo local con Codex y Sonnet abarcó análisis, implementación y revisión. Las responsabilidades quedaron relacionadas con los cambios de cada fase. | [Flujo de trabajo](../specs/multi-agent-workflow.md) e [historial](change-history.md) |

## Cómo comprobar el resultado

La historia HU-09 del [backlog final](backlog.md) se implementa en `confirm_exit` de [movements/services.py](../movements/services.py). Para comprobar su comportamiento, active el entorno del proyecto y ejecute desde la raíz:

```powershell
python -m pytest movements/tests.py -k "earliest_valid_lot or expired_and_quarantined or failed_exit" -v
```

| Caso | Resultado esperado |
|---|---|
| Hay dos lotes aptos con vencimientos distintos | Se utiliza primero el que vence antes. |
| Hay mercancía vencida o en cuarentena | Esos lotes quedan fuera del despacho. |
| Las existencias aptas son insuficientes | La salida permanece en borrador y se conservan los saldos. |

[Volver al índice de entregables](../README.md#guía-de-entregables)
