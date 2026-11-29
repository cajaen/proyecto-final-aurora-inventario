# Modelo de datos final

```mermaid
erDiagram
    USER ||--o| USER_PROFILE : posee
    USER ||--o{ AUDIT_EVENT : genera
    CATEGORY ||--o{ PRODUCT : clasifica
    PRODUCT ||--o{ PRODUCT_IMAGE : muestra
    PRODUCT ||--o{ LOT : identifica
    SUPPLIER ||--o{ LOT : origina
    LOT ||--o{ LOT_STOCK : distribuye
    STOCK_LOCATION ||--o{ LOT_STOCK : almacena
    PRODUCT ||--o{ STOCK_LEVEL : resume
    STOCK_LOCATION ||--o{ STOCK_LEVEL : ubica
    SUPPLIER ||--o{ SUPPLIER_PRODUCT : ofrece
    PRODUCT ||--o{ SUPPLIER_PRODUCT : suministra
    ENTRY ||--|{ ENTRY_LINE : contiene
    SUPPLIER ||--o{ ENTRY : remite
    EXIT ||--|{ EXIT_LINE : contiene
    RECIPIENT ||--o{ EXIT : recibe
    EXIT_LINE ||--o{ EXIT_ALLOCATION : asigna
    LOT ||--o{ EXIT_ALLOCATION : abastece
    PRODUCT ||--o{ STOCK_MOVEMENT : registra
    LOT ||--o{ STOCK_MOVEMENT : rastrea
    STOCK_LOCATION ||--o{ STOCK_MOVEMENT : ocurre
```

`LotStock` es la existencia física por lote y ubicación. `StockLevel` conserva el resumen por producto y ubicación para consultas rápidas. Ambos se actualizan dentro de los servicios transaccionales.

`ExitAllocation` explica exactamente qué lote atendió cada línea de salida. `StockMovement` conserva el libro histórico y relaciona cada variación con referencia, usuario, lote y ubicación.
