# Koperasi Inventory Management System

A PostgreSQL-backed inventory management and Point of Sale (POS) web application built for **Koperasi Lanud Abdulrachman Saleh**.

## Technology Stack

- **Frontend:** Streamlit (`streamlit>=1.40`)
- **Backend / Data Access:** Python 3.11+, `pandas>=2.2`, `python-dotenv>=1.0`
- **Database:** PostgreSQL (`psycopg[binary]>=3.2`)

## Main Features

1. **Dashboard**: Live inventory metrics (`Total Products`, `Total Stock Units`, `Low-Stock Alerts`, `Total Suppliers`, `Out of Stock`, `Inventory Cost Value`, `Inventory Retail Value`), low-stock alerts table, and category breakdown.
2. **Item Registry**: Search and filter products by name, code, barcode, brand, category (`jenis`), unit (`satuan`), and low-stock status; inspect item details; register new products; update units of measurement (`satuan`).
3. **Mitra & Suppliers**: Searchable supplier directory backed by `unf.suppliers`.
4. **Point of Sale (POS)**: Multi-item cart with unit (`satuan`) and available stock validation, subtotal calculation, and atomic PostgreSQL transactions (`SELECT ... FOR UPDATE` + `UPDATE`) that prevent negative stock and roll back on any failure.
5. **Transactions**: Session-only log of POS receipts (explicitly labeled as session-only while stock deductions persist in `unf.items`).
6. **Schema & ACID Lab**: Live PostgreSQL schema introspection and an interactive ACID `ROLLBACK` demonstration on `unf.items`.
7. **Audit Trail**: Full stock status and valuation report (`Out of Stock`, `Low Stock`, `In Stock`) and summary by unit of measurement (`satuan`).

## Architecture Overview

- `app.py`: Streamlit UI, navigation, forms, and session state.
- `services.py`: Business logic, input validation, parameterized SQL queries, and atomic POS transaction handling.
- `database.py`: Environment-based PostgreSQL connection management (`DATABASE_URL` or `DB_HOST`/`DB_PORT`/`DB_NAME`/`DB_USER`/`DB_PASSWORD`/`DB_SCHEMA`).
- `tests/test_app.py`: Automated integration and validation tests against PostgreSQL.

## Relationship to the Original Database Report

The original academic report documents a normalized 11-table schema and a SQL migration exercise. Its recorded migration results (including 251 products, 280 product-unit rows, 129 opening stock movements, and 45 data exceptions) describe that documented exercise. They are not the current application's live schema or current row counts. The inspected application database currently contains only the two source tables listed below in schema `unf`. The normalized schema has not yet been deployed to this application database.

## Database Information

The application connects to an existing PostgreSQL database (`koperasidb`, schema `unf`) with two tables:
- `unf.items` (348 source rows: `item_id`, `kode_item`, `barcode`, `nama_item`, `stok`, `satuan`, `rak`, `jenis`, `merek`, `harga_pokok`, `harga_jual`, `tipe`, `mata_uang`, `stok_min`)
- `unf.suppliers` (76 suppliers: `supplier_id`, `kode_supplier`, `nama`, `alamat`, `kota`, `provinsi`, `negara`, `kode_pos`, `telepon`, `fax`, `kontak`, `email`, `mata_uang`)

> **Note:** Because the existing schema does not include a persistent sales or stock-movement table, POS stock deductions are persisted directly to `unf.items` while sale receipts are tracked in the active Streamlit session.

## Installation

```bash
pip install -r requirements.txt
```

## Environment Configuration

Copy `.env.example` to `.env` and fill in your local PostgreSQL credentials (never commit `.env`):

```env
DB_HOST=localhost
DB_PORT=5433
DB_NAME=koperasidb
DB_USER=postgres
DB_PASSWORD=your_password_here
DB_SCHEMA=unf
```

## Running the Application

```bash
streamlit run app.py
```

## Running Tests

```bash
python -m unittest tests/test_app.py -v
```

## Application Screenshots

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Item Registry
![Item Registry](docs/screenshots/item-registry.png)

### Point of Sale (POS)
![Point of Sale](docs/screenshots/point-of-sale.png)

### Audit Trail
![Audit Trail](docs/screenshots/audit-trail.png)

### Mitra & Suppliers
![Mitra & Suppliers](docs/screenshots/mitra-suppliers.png)

### Schema & ACID Lab
![Schema & ACID Lab](docs/screenshots/schema-acid-lab.png)

## 5–7 Minute Demonstration Sequence

1. **Dashboard (1 min):** Show live PostgreSQL connection (`koperasidb` / `unf`), 348 products, 76 suppliers, low-stock alerts, and inventory valuation.
2. **Item Registry & Mitra/Suppliers (1.5 min):** Search/filter products, inspect an item, and show the `Mitra & Suppliers` directory.
3. **Point of Sale — Commit & Insufficient Stock (2 min):** Add an item to the cart, confirm the sale, and show the deducted stock persisting in `unf.items`. Attempt to order more than available stock to show rejection.
4. **Transactions & Audit Trail (1 min):** Show the session receipt in `Transactions` and the updated stock status in `Audit Trail`.
5. **Schema & ACID Lab (1 min):** Show live schema introspection (`unf.items`, `unf.suppliers`) and click **Run Simulated Failure & Rollback** to prove `ROLLBACK` restores the exact original stock.

## Known Limitations

- The existing `koperasidb` database contains only the unnormalized `unf.items` (348 rows) and `unf.suppliers` (76 rows) tables; the 11-table normalized schema from the original database report is not deployed in `koperasidb`.
- Because no persistent sales or stock-movement table exists in `koperasidb`, POS stock deductions are persisted in `unf.items`, while sale receipts in `Transactions` are held in the active Streamlit session.
