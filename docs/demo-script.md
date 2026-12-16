# Demo Script

This is a suggested presentation sequence. Only demonstrate modules that are implemented and verified at demo time.

## 1. Introduction

" This project is an inventory management application for Koperasi Lanud Abdulrachman Saleh. It uses PostgreSQL as the relational database and a Python Streamlit interface."

## 2. Database-backed dashboard

Show the dashboard and explain that its figures are retrieved from PostgreSQL rather than hard-coded sample values.

## 3. Item registry

Search for an item and show its available unit and stock information.

## 4. Point-of-sale transaction

Use a designated demo item and a small quantity. Explain the transaction sequence:

- Validate the quantity.
- Check available stock.
- Update stock.
- Record the corresponding stock movement.
- Commit the transaction.

Show the resulting stock after the sale.

## 5. Movement history and reports

Show the recorded movement and explain how the relational database preserves the connection between product, unit, and stock movement.

## 6. Integrity / rollback demonstration

If a safe test workflow is available, demonstrate that an invalid quantity or insufficient-stock sale is rejected without changing stock.

## Presenter reminder

Use a controlled demo record. Do not expose credentials, personal data, or sensitive supplier information on screen. Do not claim unimplemented functionality is complete.
