# Database Design Notes

## Two distinct database workstreams

This project contains an original normalized database design/migration exercise and a later working Streamlit prototype. They must not be described as if they currently use the same live schema.

### A. Original normalized design

The original database report documents an 11-table relational design:

- `province`
- `city`
- `category`
- `uom`
- `supplier`
- `product`
- `product_barcode`
- `product_uom`
- `item_supplier`
- `stock_movement`
- `data_exception`

The design separates reference data from operational entities. `product_uom` uses the composite key `(product_id, uom_code)`; `stock_movement` references that product-unit pair. `item_supplier` models the many-to-many relationship between products and suppliers. `data_exception` stores rejected source rows as JSONB payloads.

The original report records migration results of 251 products, 280 product-unit rows, 77 valid barcodes, 9 inferred item-supplier links, 129 opening stock movements, and 45 data exceptions. These figures describe the documented normalized migration exercise; they are not the row counts or schema of the current application database.

### B. Current application database

The current Streamlit application connects to PostgreSQL database `koperasidb`, schema `unf`, and operates on:

- `unf.items` — 348 source item rows.
- `unf.suppliers` — 76 source supplier rows.

The current inspected database instance does **not** contain the 11 normalized tables listed above. Application queries must therefore use the actual UNF columns and must not assume that `product`, `product_uom`, `stock_movement`, or other normalized tables exist.

## Relationship concepts in the normalized design

- `province` 1:N `city`
- `city` 1:N `supplier`
- `category` 1:N `product`
- `uom` 1:N `product` through the base unit
- `product` 1:N `product_barcode`
- `product` M:N `uom` through `product_uom`
- `product` M:N `supplier` through `item_supplier`
- `product_uom` 1:N `stock_movement`

These are design relationships, not relationships currently deployed in the prototype's live database.

## Current POS transaction behavior

The prototype validates positive quantities and available stock, locks the target row with `SELECT ... FOR UPDATE`, and updates `unf.items.stok` within a PostgreSQL transaction. A failed operation is rolled back.

The current database has no persistent sales or stock-movement table. Receipt details are held in Streamlit session state. Consequently, stock deductions persist in PostgreSQL, but the receipt history does not survive a session reset or application restart. Do not describe this implementation as writing to `stock_movement`.

## Transaction integrity in the original SQL exercise

The original SQL report separately documents an atomic transaction that updates `product_uom.stock` and inserts a `stock_movement` row, plus a rollback caused by an invalid movement type. This is evidence for the normalized SQL experiment, not the current UNF-backed application workflow.

## Inspect the live schema

Use this query before writing database-specific code:

```sql
SELECT table_schema, table_name, column_name, data_type,
       is_nullable, ordinal_position
FROM information_schema.columns
WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
ORDER BY table_schema, table_name, ordinal_position;
```

Inspect primary keys, foreign keys, unique constraints, and check constraints separately before implementing joins or writes.

## Data protection

Do not run destructive DDL, reset opening stock, or alter source data as part of ordinary application setup. Use controlled test records or a documented reversible demo procedure. Any future migration to the normalized schema should be planned, backed up, and verified independently before switching the application.
