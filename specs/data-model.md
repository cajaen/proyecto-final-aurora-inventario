# Modelo de datos

```mermaid
erDiagram
    CATEGORY ||--o{ CATEGORY : contiene
    CATEGORY ||--o{ PRODUCT : clasifica
    PRODUCT ||--o{ PRODUCT_IMAGE : muestra
    PRODUCT ||--o{ STOCK_LEVEL : mantiene
    STOCK_LOCATION ||--o{ STOCK_LEVEL : ubica
    SUPPLIER ||--o{ SUPPLIER_PRODUCT : ofrece
    PRODUCT ||--o{ SUPPLIER_PRODUCT : suministrado
    ENTRY ||--|{ ENTRY_LINE : contiene
    EXIT ||--|{ EXIT_LINE : contiene
    PRODUCT ||--o{ STOCK_MOVEMENT : registra
    STOCK_LOCATION ||--o{ STOCK_MOVEMENT : ocurre
```

`StockLevel` conserva la existencia actual por ubicación. `StockMovement` representa el historial inmutable que explica cada variación.
