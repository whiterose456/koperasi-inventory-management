# Application Architecture

## Overview

The planned application uses a simple three-layer structure:

1. **Presentation:** Streamlit pages and interactive widgets.
2. **Application / data access:** Python functions for validation, business rules, and parameterized SQL.
3. **Persistence:** The existing PostgreSQL database.

```mermaid
flowchart TD
    A[User] --> B[Streamlit UI]
    B --> C[Python application logic]
    C --> D[Validation and transaction boundary]
    D --> E[(Existing PostgreSQL database)]
    E --> C
    C --> B
```

## Design principles

- Keep database connection handling in a dedicated module.
- Keep SQL parameterized; never concatenate user input into SQL.
- Separate read operations from stock-changing operations.
- Use explicit transactions for sale / stock movement workflows.
- Roll back on errors so stock and movement records cannot become inconsistent.
- Keep secrets in environment variables, not source control.

## Deployment for the project demo

The initial target is a local Streamlit run on the demo computer. Cloud deployment is optional and should only be considered after database connectivity, network access, and credential handling are confirmed.

## Important implementation note

The real PostgreSQL schema must be introspected before implementation. This document describes application architecture, not an assertion that the code or modules already exist.
