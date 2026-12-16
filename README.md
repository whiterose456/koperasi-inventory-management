# Koperasi Inventory Management System

A database-driven inventory management application for **Koperasi Lanud Abdulrachman Saleh**.

This project is being developed for a Database Technology final project. It aims to provide an interface for managing product records, suppliers, stock movements, sales, and inventory reporting using an existing PostgreSQL database.

> **Current status:** Initial repository documentation and configuration scaffold. The Streamlit application and database integration have not yet been implemented or verified. The modules below describe planned scope, not completed functionality.

## Objectives

- Centralize product and supplier information.
- Track stock through recorded inventory movements.
- Support a simple point-of-sale workflow.
- Demonstrate relational database design, constraints, and transaction handling.
- Provide traceability through reports and movement history.

## Planned modules

| Module | Purpose | Status |
|---|---|---|
| Dashboard | Inventory and supplier overview | Planned |
| Item Registry | Browse and search product records | Planned |
| Supplier Management | Supplier information | Planned |
| Point of Sale | Record sales and update stock atomically | Planned |
| Inventory Reports | Stock and movement summaries | Planned |
| Audit Trail | Review recorded inventory changes | Planned |

## Technology

- PostgreSQL
- Python and Streamlit
- psycopg
- Pandas
- python-dotenv

## Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit interface]
    UI --> BL[Python application logic]
    BL --> DB[(Existing PostgreSQL database)]
    DB --> BL
    BL --> UI
```

The application must inspect and use the actual database schema rather than assume column names or modify the existing schema.

## Repository structure

```text
.
├── app.py
├── database.py
├── requirements.txt
├── .env.example
├── .gitignore
├── docs/
│   ├── architecture.md
│   ├── database-design.md
│   ├── features.md
│   └── demo-script.md
├── assets/
│   └── screenshots/
└── tests/
    └── README.md
```

## Getting started

### Requirements

- Python 3.10+
- Access to the existing PostgreSQL database
- Database connection credentials

### 1. Clone

```bash
git clone https://github.com/whiterose456/koperasi-inventory-management.git
cd koperasi-inventory-management
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Copy `.env.example` to `.env` and set `DATABASE_URL` to your PostgreSQL connection string. Never commit `.env` or publish database credentials.

### 5. Run

After `app.py` and `database.py` are implemented:

```bash
streamlit run app.py
```

## Database safety principles

- Do not drop, recreate, or silently alter the existing schema.
- Inspect real table definitions, keys, constraints, and data types before writing queries.
- Use parameterized SQL for user-provided values.
- Use database transactions for stock-changing operations.
- Validate quantity and available stock before committing a sale.
- Follow the database's existing stock-movement quantity convention.
- Test with controlled demo data; do not corrupt opening-stock or migration records.

## Documentation

- [Architecture](docs/architecture.md)
- [Database design](docs/database-design.md)
- [Feature scope](docs/features.md)
- [Demo script](docs/demo-script.md)
- [Testing notes](tests/README.md)

## Screenshots

Add screenshots of the actual running application to `assets/screenshots/` as features are completed. Do not present mockups as proof of working functionality.

## Roadmap

- [ ] Inspect and document the actual PostgreSQL schema.
- [ ] Implement and test database connectivity.
- [ ] Build dashboard queries against verified columns.
- [ ] Build item registry and search.
- [ ] Implement an atomic point-of-sale transaction.
- [ ] Add supplier views and inventory reports.
- [ ] Add stock movement history.
- [ ] Run end-to-end tests and capture screenshots.

## Academic context

Prepared for a Database Technology final project, demonstrating how a normalized relational database can support an operational inventory workflow.

## License

No license has been selected yet. All rights remain with the project owner unless a license is added.
