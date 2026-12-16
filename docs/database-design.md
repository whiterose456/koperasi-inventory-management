# Database Design Notes

## Context

The project uses an existing normalized PostgreSQL schema for cooperative inventory management. The project materials describe 11 tables:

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

## Relationship concepts

The schema separates reference data (such as categories, units of measure, provinces, and cities) from operational entities (products, suppliers, and stock movements).

The documented design uses a composite product-unit identity in `product_uom` consisting of `(product_id, uom_code)`; stock movements refer to the corresponding product and unit. Verify the live constraints and exact column definitions before writing application queries.

## Inspect the live schema

Run this query in pgAdmin or another PostgreSQL client to inspect columns and data types:

```sql
SELECT
    table_name,
    column_name,
    data_type,
    is_nullable,
    ordinal_position
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN (
    'province', 'city', 'category', 'uom', 'supplier',
    'product', 'product_barcode', 'product_uom',
    'item_supplier', 'stock_movement', 'data_exception'
  )
ORDER BY table_name, ordinal_position;
```

Inspect primary and foreign keys separately before implementing joins or writes.

## Transaction integrity

A sale should be implemented as one database transaction:

1. Validate the requested quantity.
2. Decrease stock only when sufficient stock exists.
3. Insert the corresponding stock movement using the schema's established sign convention.
4. Commit only when both operations succeed.
5. Roll back if any step fails.

Do not assume whether sale quantities are stored as negative or positive values; verify existing records and constraints first.

## Data protection

Do not run destructive DDL, reset opening stock, or alter the migration dataset as part of ordinary application setup. Use controlled test records or a documented reversible demo procedure.
