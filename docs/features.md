# Feature Scope

This document describes the intended application scope. A feature should only be marked complete after it has been implemented and tested against the real PostgreSQL database.

## 1. Dashboard

- Show high-level product, supplier, and inventory indicators.
- Derive values from live database queries.
- Handle empty or unavailable data gracefully.

## 2. Item Registry

- List and search products.
- Display relevant category and unit information.
- Show stock using the product-unit relationship.
- Avoid hard-coded demo rows.

## 3. Supplier Management

- List supplier records.
- Display relevant contact and location information where available.
- Use parameterized filters.

## 4. Point of Sale

- Select an existing product and unit.
- Validate positive quantities.
- Check available stock.
- Update stock and record the stock movement atomically.
- Display the resulting stock and transaction outcome.

## 5. Inventory Reports

- Summarize current stock and recorded movements.
- Make units and quantity conventions explicit.
- Use database-derived results.

## 6. Audit Trail

- Display stock movement history.
- Show movement type, quantity, timestamp, and note where the actual schema provides them.
- Do not claim this is a complete audit log unless the database supports that guarantee.

## Acceptance criteria

- Application connects to the intended PostgreSQL database.
- Displayed records come from that database.
- Invalid quantities are rejected.
- Insufficient stock does not produce a successful sale.
- A successful sale changes stock and creates its movement record in one transaction.
- Failed transactions roll back.
