# Feature Scope and Implementation Status

This document describes the current Streamlit prototype. The original normalized 11-table schema is a separate database-design/migration workstream and is not deployed in the current application database.

## Current database

- PostgreSQL database: `koperasidb`
- Schema: `unf`
- `unf.items`: 348 rows
- `unf.suppliers`: 76 rows

## Implemented modules

### 1. Dashboard
- Shows inventory and supplier metrics from database queries.
- Displays low-stock alerts and category breakdowns.
- Handles database connection status.

### 2. Item Registry
- Lists and searches source item records.
- Supports filtering using available source columns.
- Displays item details.
- Supports registering an item and updating its unit.

### 3. Mitra & Suppliers
- Displays and searches supplier records from `unf.suppliers`.

### 4. Point of Sale
- Supports a multi-item cart.
- Validates positive quantities and available stock.
- Uses `SELECT ... FOR UPDATE` and PostgreSQL transaction handling.
- Updates stock in `unf.items`.
- Rolls back failed operations.

**Important:** POS does not currently insert a record into a persistent sales or `stock_movement` table because neither exists in the inspected application database.

### 5. Transactions
- Displays POS receipts stored in Streamlit session state.
- Receipt history is temporary and is lost when the session is reset or the application restarts.
- Stock deductions themselves persist in PostgreSQL.

### 6. Schema & ACID Lab
- Introspects the live database schema.
- Provides a controlled simulated failure/rollback demonstration against the current stock table.
- Does not demonstrate writes to the normalized `stock_movement` ledger.

### 7. Audit Trail
- Displays stock status and inventory valuation.
- Provides inventory summaries by unit of measurement.
- Does not currently provide a persistent stock movement history.

## Verification

The repository's recorded verification run reports 9 automated tests passing:

```bash
python -m unittest tests/test_app.py -v
```

These tests support the tested application behaviors; they do not establish that the normalized 11-table schema is deployed.

## Original normalized design (not currently integrated)

The original database report documents 11 tables: `province`, `city`, `category`, `uom`, `supplier`, `product`, `product_barcode`, `product_uom`, `item_supplier`, `stock_movement`, and `data_exception`.

The report records a migration output of 251 products, 280 product-unit rows, 77 barcodes, 9 item-supplier links, 129 opening stock movements, and 45 data exceptions. These are documented SQL migration results, not current live application table counts.

## Future acceptance criteria

- Deploy and verify the normalized schema in the intended database.
- Adapt item and supplier workflows to the normalized relations.
- Record every successful sale in a persistent sales/stock-movement ledger.
- Update stock and insert the ledger record in one transaction.
- Persist receipt and transaction history.
- Provide a movement-history report based on the persistent ledger.
- Run integration tests against the normalized schema.
