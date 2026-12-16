# Coordinación de agentes y revisión humana

El responsable del proyecto trabajó en un entorno local con Codex y Sonnet. La dirección humana definió el alcance, evaluó propuestas y revisó cambios. La [bitácora histórica](https://github.com/cajaen/proyecto-final-aurora-inventario/blob/618098d381b83866396f8d21cc4f6eb2e4174666/specs/ai-development-log.md) permite agrupar las seis funciones en tres etapas. El diagrama resume responsabilidades y criterios de decisión. Cada etapa entrega a la siguiente un resultado verificable en el repositorio.

```mermaid
flowchart TD
    A["Dirección humana define el problema"] --> B["Análisis y arquitectura"]
    B --> C["Implementación por historia"]
    C --> D["Revisión funcional y pruebas"]
    D --> E{"¿Cumple los criterios?"}
    E -->|Requiere ajuste| C
    E -->|Sí| F["Revisión humana e integración"]
    F --> G["Verificación en GitHub Actions"]
```

| Etapa | Roles recuperados | Evidencia del resultado |
|---|---|---|
| Planificación | Analista y arquitecto | La base inicial `d556091` organiza los módulos. El [resultado esperado](outcome.md) delimita el problema de inventario. |
| Implementación | Implementador y revisor, desarrollador y revisor funcional | El [PR 8](https://github.com/cajaen/proyecto-final-aurora-inventario/pull/8) integra movimientos. El [PR 9](https://github.com/cajaen/proyecto-final-aurora-inventario/pull/9) incorpora administración, proveedores y reportes. |
| Verificación y operación | Implementador y evaluador de pruebas, especialista de calidad y seguridad, ingeniero de plataforma y revisor operativo | El [PR 10](https://github.com/cajaen/proyecto-final-aurora-inventario/pull/10) incorpora PDF y controles de seguridad. El [PR 11](https://github.com/cajaen/proyecto-final-aurora-inventario/pull/11) prepara el despliegue. |

## Decisión de producto y comprobación

La dirección humana acotó la solución a inventario y vigencia. El cambio `4f07cb4` incorporó lotes y vencimientos. Para evaluar la salida automática se comprobaron dos condiciones independientes en las [pruebas de movimientos](../movements/tests.py).

1. El lote válido con vencimiento más cercano debe consumirse primero.
2. Una salida con saldo insuficiente debe permanecer en borrador y conservar las existencias.

La [bitácora final](ai-development-log.md) distingue la participación declarada por el responsable y los resultados que pueden comprobarse en Git.
