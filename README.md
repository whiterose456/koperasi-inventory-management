# Koperasi Inventory Management System

A PostgreSQL-backed inventory management and Point of Sale (POS) web application built for **Koperasi Lanud Abdulrachman Saleh**.

## Technology Stack

- **Frontend:** Streamlit (`streamlit>=1.40`)
- **Backend / Data Access:** Python 3.11+, `pandas>=2.2`, `python-dotenv>=1.0`
- **Database:** PostgreSQL (`psycopg[binary]>=3.2`)

## Main Features

1. **Dashboard**
   - Live inventory metrics from PostgreSQL: total products, total stock units, low-stock alerts, out-of-stock count, total suppliers, and inventory cost/retail valuation.
   - Low-stock alerts table and inventory breakdown by category (`jenis`).
2. **Item Registry**
   - Search and filter products by name, code, barcode, brand, category (`jenis`), unit (`satuan`), and low-stock status.
   - Inspect full item details, register new products, update units of measurement (`satuan`), and browse the supplier directory.
3. **Point of Sale (POS)**
   - Multi-item cart with unit (`satuan`) and available stock validation, subtotal calculation, and total price.
   - Atomic PostgreSQL transactions (`SELECT ... FOR UPDATE` + `UPDATE`) that prevent negative stock and roll back on any failure.
4. **Audit & Reports**
   - Full stock status and valuation report (`Out of Stock`, `Low Stock`, `In Stock`).
   - Inventory summary by unit of measurement (`satuan`) and session sales log.

## Architecture Overview

- `app.py`: Streamlit UI, navigation, forms, and session state.
- `services.py`: Business logic, input validation, parameterized SQL queries, and atomic POS transaction handling.
- `database.py`: Environment-based PostgreSQL connection management (`DATABASE_URL` or `DB_HOST`/`DB_PORT`/`DB_NAME`/`DB_USER`/`DB_PASSWORD`/`DB_SCHEMA`).
- `tests/test_app.py`: Automated integration and validation tests against PostgreSQL.

## Database Information

The application connects to an existing PostgreSQL database (`koperasidb`, schema `unf`) with two tables:
- `unf.items` (348 products: `item_id`, `kode_item`, `barcode`, `nama_item`, `stok`, `satuan`, `rak`, `jenis`, `merek`, `harga_pokok`, `harga_jual`, `tipe`, `mata_uang`, `stok_min`)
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

### Audit & Reports
![Audit & Reports](docs/screenshots/audit-reports.png)
