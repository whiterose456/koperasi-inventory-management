# Demo Script

This script describes the current Streamlit prototype. Do not present planned normalized-schema features as already implemented.

## 1. Introduction

"This project is an inventory management prototype for Koperasi Lanud Abdulrachman Saleh. It uses Python, Streamlit, and PostgreSQL. The current application connects to the existing source tables in the `unf` schema."

## 2. Dashboard

Show live database connection status, item and supplier metrics, low-stock alerts, and inventory valuation.

## 3. Item Registry and suppliers

Search for an item, inspect its details, and show the supplier directory backed by `unf.suppliers`.

## 4. Point-of-sale transaction

Use a designated demo item and a small quantity.

Explain the actual application flow:
- Validate the item and positive quantity.
- Lock the relevant stock row with `SELECT ... FOR UPDATE`.
- Check available stock.
- Update `unf.items.stok`.
- Commit the transaction on success.
- Roll back on failure.

Show that the stock deduction persists in PostgreSQL.

## 5. Transactions and reports

Show the receipt in the Transactions page and explain that the receipt is held in the active Streamlit session. Then show the current stock status and valuation in Audit Trail.

Do not describe the Transactions page as a persistent database ledger.

## 6. Schema & ACID Lab

Show the live schema introspection, which should identify `unf.items` and `unf.suppliers`. Run the simulated failure/rollback demonstration and show that the stock value is restored.

Explain that this demonstrates rollback behavior on the current UNF-backed prototype. It is distinct from the original SQL report's normalized-schema experiment, where a stock update and `stock_movement` insert were tested together.

## 7. Architecture and limitations

Explain the distinction:
- The original database report documents an 11-table normalized design and its SQL migration experiment.
- The current Streamlit prototype operates on the two existing UNF source tables.
- Persistent sales receipts and stock-movement history are future development items.

## Presenter reminder

Use a controlled demo record. Do not expose credentials or sensitive supplier information. Do not claim that the current app uses the normalized 11-table schema or writes to `stock_movement`.
