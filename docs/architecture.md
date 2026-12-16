# Application Architecture

## Current implemented architecture

The working prototype is a Python / Streamlit application connected to PostgreSQL. Its source is organized into three practical layers:

1. **Presentation:** `app.py` — Streamlit navigation, pages, forms, and session state.
2. **Application and data access:** `services.py` — validation, business rules, parameterized SQL, reporting queries, and POS transaction handling.
3. **Persistence:** `database.py` — environment-based PostgreSQL connection management.

```mermaid
flowchart TD
    U[User] --> UI[Streamlit UI: app.py]
    UI --> S[Services: services.py]
    S --> V[Validation and business rules]
    S --> TX[PostgreSQL transaction]
    TX --> DB[(koperasidb / unf.items and unf.suppliers)]
    DB --> S
    S --> UI
```

## Current database boundary

The inspected application database contains two source tables:

- `unf.items` — 348 rows.
- `unf.suppliers` — 76 rows.

The current app does not connect to the normalized 11-table schema described in the original database-design report. The normalized design and its recorded migration results are retained as a separate SQL/database-design workstream.

## Implemented POS flow

1. Validate requested item, unit, and positive quantity.
2. Begin a PostgreSQL transaction.
3. Select and lock the relevant item row using `SELECT ... FOR UPDATE`.
4. Reject the operation if available stock is insufficient.
5. Update `unf.items.stok`.
6. Commit on success; roll back if an operation fails.

The application does not currently insert a persistent sales or stock-movement row. Receipt information is stored in Streamlit session state only.

## Current modules

- Dashboard
- Item Registry
- Mitra & Suppliers
- Point of Sale
- Transactions
- Schema & ACID Lab
- Audit Trail

The Audit Trail page currently provides stock status, inventory valuation, and summary-by-unit reports. It is not a persistent movement ledger.

## Design principles

- Keep database connection handling in `database.py`.
- Keep SQL parameterized; never concatenate user input into SQL.
- Separate read operations from stock-changing operations.
- Use explicit transactions for stock-changing workflows.
- Roll back on errors.
- Keep secrets in environment variables, not source control.
- Describe only features that are implemented and tested.

## Future normalized architecture

The intended next stage is to migrate and verify the 11-table normalized schema, then adapt the application data-access layer to use `product`, `product_uom`, `supplier`, `item_supplier`, and `stock_movement`. A successful POS operation should update stock and insert its movement record within the same transaction. Persistent receipt history should be designed explicitly rather than relying on session state.

## Local demonstration

The current target is a local Streamlit run:

```bash
streamlit run app.py
```

Cloud deployment is optional and should only be considered after database connectivity, network access, and credential handling are confirmed.
