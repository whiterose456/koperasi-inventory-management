from __future__ import annotations

import logging
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from psycopg.rows import dict_row

from database import get_connection

logger = logging.getLogger(__name__)


class ValidationError(ValueError):
    """Raised when user input fails validation."""


class InsufficientStockError(RuntimeError):
    """Raised when requested sale quantity exceeds available stock."""


def _to_decimal(value: Any, field_name: str) -> Decimal:
    try:
        dec = Decimal(str(value))
    except Exception as exc:
        raise ValidationError(f"{field_name} must be a valid number.") from exc
    if dec.is_nan() or dec.is_infinite():
        raise ValidationError(f"{field_name} must be a finite number.")
    return dec


# ---------------------------------------------------------------------------
# Dashboard queries
# ---------------------------------------------------------------------------

def get_dashboard_metrics() -> dict[str, Any]:
    """Return high-level inventory and supplier metrics from PostgreSQL."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT
                    COUNT(*)::int AS total_items,
                    COALESCE(SUM(stok), 0) AS total_stock_units,
                    COUNT(*) FILTER (
                        WHERE COALESCE(stok, 0) <= COALESCE(stok_min, 0)
                    )::int AS low_stock_count,
                    COUNT(*) FILTER (
                        WHERE COALESCE(stok, 0) <= 0
                    )::int AS out_of_stock_count,
                    COALESCE(SUM(COALESCE(stok, 0) * COALESCE(harga_pokok, 0)), 0) AS total_cost_value,
                    COALESCE(SUM(COALESCE(stok, 0) * COALESCE(harga_jual, 0)), 0) AS total_retail_value
                FROM items
                """
            )
            item_metrics = cur.fetchone()

            cur.execute("SELECT COUNT(*)::int AS total_suppliers FROM suppliers")
            supplier_metrics = cur.fetchone()

    return {
        **item_metrics,
        **supplier_metrics,
    }


def get_low_stock_items(limit: int = 25) -> list[dict[str, Any]]:
    """Return items at or below their minimum stock threshold."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT
                    item_id,
                    kode_item,
                    nama_item,
                    satuan,
                    COALESCE(stok, 0) AS stok,
                    COALESCE(stok_min, 0) AS stok_min,
                    jenis,
                    merek,
                    rak
                FROM items
                WHERE COALESCE(stok, 0) <= COALESCE(stok_min, 0)
                ORDER BY COALESCE(stok, 0) ASC, nama_item ASC
                LIMIT %s
                """,
                (limit,),
            )
            return cur.fetchall()


def get_inventory_by_category() -> list[dict[str, Any]]:
    """Return item counts and stock totals grouped by jenis (category)."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT
                    COALESCE(NULLIF(TRIM(jenis), ''), 'Uncategorized') AS category,
                    COUNT(*)::int AS item_count,
                    COALESCE(SUM(stok), 0) AS total_stock,
                    COALESCE(SUM(COALESCE(stok, 0) * COALESCE(harga_jual, 0)), 0) AS retail_value
                FROM items
                GROUP BY 1
                ORDER BY item_count DESC, category ASC
                """
            )
            return cur.fetchall()


# ---------------------------------------------------------------------------
# Item Registry & Suppliers
# ---------------------------------------------------------------------------

def get_item_filter_options() -> dict[str, list[str]]:
    """Return distinct category (jenis) and unit (satuan) values."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT TRIM(jenis) FROM items WHERE jenis IS NOT NULL AND TRIM(jenis) <> '' ORDER BY 1"
            )
            categories = [r[0] for r in cur.fetchall()]
            cur.execute(
                "SELECT DISTINCT TRIM(satuan) FROM items WHERE satuan IS NOT NULL AND TRIM(satuan) <> '' ORDER BY 1"
            )
            units = [r[0] for r in cur.fetchall()]
    return {"categories": categories, "units": units}


def list_items(
    search: str = "",
    jenis: str | None = None,
    satuan: str | None = None,
    low_stock_only: bool = False,
    limit: int = 500,
) -> list[dict[str, Any]]:
    """List items with optional parameterized filters."""
    conditions: list[str] = []
    params: list[Any] = []

    if search.strip():
        like = f"%{search.strip()}%"
        conditions.append(
            "(nama_item ILIKE %s OR COALESCE(kode_item, '') ILIKE %s OR COALESCE(barcode, '') ILIKE %s OR COALESCE(merek, '') ILIKE %s)"
        )
        params.extend([like, like, like, like])

    if jenis and jenis != "All":
        conditions.append("TRIM(jenis) = %s")
        params.append(jenis)

    if satuan and satuan != "All":
        conditions.append("TRIM(satuan) = %s")
        params.append(satuan)

    if low_stock_only:
        conditions.append("COALESCE(stok, 0) <= COALESCE(stok_min, 0)")

    where_sql = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    params.append(limit)

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                f"""
                SELECT
                    item_id,
                    kode_item,
                    barcode,
                    nama_item,
                    COALESCE(stok, 0) AS stok,
                    satuan,
                    rak,
                    jenis,
                    merek,
                    COALESCE(harga_pokok, 0) AS harga_pokok,
                    COALESCE(harga_jual, 0) AS harga_jual,
                    tipe,
                    mata_uang,
                    COALESCE(stok_min, 0) AS stok_min
                FROM items
                {where_sql}
                ORDER BY nama_item ASC
                LIMIT %s
                """,
                params,
            )
            return cur.fetchall()


def get_item_by_id(item_id: int) -> dict[str, Any] | None:
    """Fetch a single item by item_id."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT
                    item_id, kode_item, barcode, nama_item,
                    COALESCE(stok, 0) AS stok, satuan, rak, jenis, merek,
                    COALESCE(harga_pokok, 0) AS harga_pokok,
                    COALESCE(harga_jual, 0) AS harga_jual,
                    tipe, mata_uang, COALESCE(stok_min, 0) AS stok_min
                FROM items
                WHERE item_id = %s
                """,
                (item_id,),
            )
            return cur.fetchone()


def create_item(
    nama_item: str,
    satuan: str,
    stok: float | Decimal = 0,
    harga_pokok: float | Decimal = 0,
    harga_jual: float | Decimal = 0,
    stok_min: float | Decimal = 0,
    kode_item: str | None = None,
    barcode: str | None = None,
    jenis: str | None = None,
    merek: str | None = None,
    rak: str | None = None,
) -> dict[str, Any]:
    """Register a new item in unf.items with validated inputs."""
    name_clean = nama_item.strip()
    unit_clean = satuan.strip()
    if not name_clean:
        raise ValidationError("Item name (nama_item) is required.")
    if not unit_clean:
        raise ValidationError("Unit of measurement (satuan) is required.")

    stok_dec = _to_decimal(stok, "Initial stock")
    cost_dec = _to_decimal(harga_pokok, "Cost price")
    sell_dec = _to_decimal(harga_jual, "Selling price")
    min_dec = _to_decimal(stok_min, "Minimum stock")

    if stok_dec < 0 or cost_dec < 0 or sell_dec < 0 or min_dec < 0:
        raise ValidationError("Stock and prices cannot be negative.")

    with get_connection() as conn:
        with conn.transaction():
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute("SELECT COALESCE(MAX(item_id), 0) + 1 AS next_id FROM items")
                next_id = cur.fetchone()["next_id"]
                cur.execute(
                    """
                    INSERT INTO items (
                        item_id, kode_item, barcode, nama_item, stok, satuan,
                        rak, jenis, merek, harga_pokok, harga_jual, stok_min
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING item_id, nama_item, satuan, stok, harga_jual
                    """,
                    (
                        next_id,
                        kode_item.strip() if kode_item and kode_item.strip() else None,
                        barcode.strip() if barcode and barcode.strip() else None,
                        name_clean,
                        stok_dec,
                        unit_clean,
                        rak.strip() if rak and rak.strip() else None,
                        jenis.strip() if jenis and jenis.strip() else None,
                        merek.strip() if merek and merek.strip() else None,
                        cost_dec,
                        sell_dec,
                        min_dec,
                    ),
                )
                return cur.fetchone()


def update_item_uom(item_id: int, satuan: str) -> dict[str, Any]:
    """Update the unit of measurement (satuan) for an existing item."""
    unit_clean = satuan.strip()
    if not unit_clean:
        raise ValidationError("Unit of measurement (satuan) cannot be empty.")

    with get_connection() as conn:
        with conn.transaction():
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    """
                    UPDATE items
                    SET satuan = %s
                    WHERE item_id = %s
                    RETURNING item_id, nama_item, satuan
                    """,
                    (unit_clean, item_id),
                )
                updated = cur.fetchone()
                if not updated:
                    raise ValidationError(f"Item ID {item_id} not found.")
                return updated


def list_suppliers(search: str = "", limit: int = 200) -> list[dict[str, Any]]:
    """List suppliers with optional parameterized search."""
    params: list[Any] = []
    where_sql = ""
    if search.strip():
        like = f"%{search.strip()}%"
        where_sql = (
            "WHERE nama ILIKE %s OR COALESCE(kode_supplier, '') ILIKE %s OR COALESCE(kota, '') ILIKE %s"
        )
        params.extend([like, like, like])
    params.append(limit)

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                f"""
                SELECT
                    supplier_id, kode_supplier, nama, kota, provinsi,
                    telepon, kontak, email, mata_uang
                FROM suppliers
                {where_sql}
                ORDER BY nama ASC
                LIMIT %s
                """,
                params,
            )
            return cur.fetchall()


# ---------------------------------------------------------------------------
# Point of Sale (Transactional)
# ---------------------------------------------------------------------------

def process_sale(cart_items: list[dict[str, Any]], note: str = "") -> dict[str, Any]:
    """
    Execute an atomic POS sale against unf.items.

    Each entry in cart_items must have:
      - item_id: int
      - quantity: int | float | Decimal (> 0)
      - expected_satuan: optional str (validated against item's satuan if provided)

    All stock checks and deductions run inside a single PostgreSQL transaction
    with row-level locking (SELECT ... FOR UPDATE). Any failure rolls back
    all changes.
    """
    if not cart_items:
        raise ValidationError("Cart is empty. Add at least one item.")

    normalized: list[tuple[int, Decimal, str | None]] = []
    seen_ids: set[int] = set()
    for entry in cart_items:
        item_id = int(entry["item_id"])
        if item_id in seen_ids:
            raise ValidationError(f"Duplicate item_id {item_id} in cart.")
        seen_ids.add(item_id)

        qty = _to_decimal(entry["quantity"], "Quantity")
        if qty <= 0:
            raise ValidationError("Quantity must be greater than zero.")
        expected_satuan = entry.get("expected_satuan")
        normalized.append((item_id, qty, expected_satuan))

    receipt_lines: list[dict[str, Any]] = []
    total_amount = Decimal("0")

    with get_connection() as conn:
        with conn.transaction():
            with conn.cursor(row_factory=dict_row) as cur:
                for item_id, qty, expected_satuan in normalized:
                    cur.execute(
                        """
                        SELECT item_id, nama_item, satuan, COALESCE(stok, 0) AS stok, COALESCE(harga_jual, 0) AS harga_jual
                        FROM items
                        WHERE item_id = %s
                        FOR UPDATE
                        """,
                        (item_id,),
                    )
                    row = cur.fetchone()
                    if not row:
                        raise ValidationError(f"Item ID {item_id} does not exist.")

                    if expected_satuan is not None and (row["satuan"] or "") != expected_satuan:
                        raise ValidationError(
                            f"Unit mismatch for {row['nama_item']}: expected {expected_satuan!r}, found {row['satuan']!r}."
                        )

                    available = Decimal(str(row["stok"]))
                    if available < qty:
                        raise InsufficientStockError(
                            f"Insufficient stock for '{row['nama_item']}': available {available}, requested {qty}."
                        )

                    cur.execute(
                        """
                        UPDATE items
                        SET stok = COALESCE(stok, 0) - %s
                        WHERE item_id = %s AND COALESCE(stok, 0) >= %s
                        RETURNING stok
                        """,
                        (qty, item_id, qty),
                    )
                    updated = cur.fetchone()
                    if not updated:
                        raise InsufficientStockError(
                            f"Insufficient stock for '{row['nama_item']}' during update."
                        )

                    unit_price = Decimal(str(row["harga_jual"]))
                    subtotal = unit_price * qty
                    total_amount += subtotal

                    receipt_lines.append(
                        {
                            "item_id": item_id,
                            "nama_item": row["nama_item"],
                            "satuan": row["satuan"] or "-",
                            "quantity": qty,
                            "unit_price": unit_price,
                            "subtotal": subtotal,
                            "remaining_stock": Decimal(str(updated["stok"])),
                        }
                    )

    logger.info("Processed POS sale: %d line(s), total=%s", len(receipt_lines), total_amount)
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "lines": receipt_lines,
        "total_amount": total_amount,
        "note": note.strip(),
    }


# ---------------------------------------------------------------------------
# Audit & Reports
# ---------------------------------------------------------------------------

def get_stock_status_report() -> list[dict[str, Any]]:
    """Return full inventory valuation and stock status report."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT
                    item_id,
                    kode_item,
                    nama_item,
                    satuan,
                    COALESCE(stok, 0) AS stok,
                    COALESCE(stok_min, 0) AS stok_min,
                    COALESCE(harga_pokok, 0) AS harga_pokok,
                    COALESCE(harga_jual, 0) AS harga_jual,
                    COALESCE(stok, 0) * COALESCE(harga_pokok, 0) AS cost_value,
                    COALESCE(stok, 0) * COALESCE(harga_jual, 0) AS retail_value,
                    CASE
                        WHEN COALESCE(stok, 0) <= 0 THEN 'Out of Stock'
                        WHEN COALESCE(stok, 0) <= COALESCE(stok_min, 0) THEN 'Low Stock'
                        ELSE 'In Stock'
                    END AS stock_status
                FROM items
                ORDER BY
                    CASE
                        WHEN COALESCE(stok, 0) <= 0 THEN 0
                        WHEN COALESCE(stok, 0) <= COALESCE(stok_min, 0) THEN 1
                        ELSE 2
                    END,
                    nama_item ASC
                """
            )
            return cur.fetchall()


def get_inventory_summary_by_uom() -> list[dict[str, Any]]:
    """Return item counts and stock totals grouped by unit of measurement (satuan)."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT
                    COALESCE(NULLIF(TRIM(satuan), ''), 'Unspecified') AS satuan,
                    COUNT(*)::int AS item_count,
                    COALESCE(SUM(stok), 0) AS total_stock
                FROM items
                GROUP BY 1
                ORDER BY item_count DESC, satuan ASC
                """
            )
            return cur.fetchall()


# ---------------------------------------------------------------------------
# Schema Introspection & ACID Lab
# ---------------------------------------------------------------------------

def get_schema_overview() -> list[dict[str, Any]]:
    """Inspect all non-system schemas and tables in the connected PostgreSQL database."""
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT table_schema, table_name, table_type
                FROM information_schema.tables
                WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
                ORDER BY table_schema, table_name
                """
            )
            tables = cur.fetchall()
            results: list[dict[str, Any]] = []
            for t in tables:
                schema_name = t["table_schema"]
                table_name = t["table_name"]
                cur.execute(f'SELECT COUNT(*)::int AS cnt FROM "{schema_name}"."{table_name}"')
                cnt = cur.fetchone()["cnt"]
                results.append(
                    {
                        "schema": schema_name,
                        "table": table_name,
                        "type": t["table_type"],
                        "row_count": cnt,
                    }
                )
            return results


class _SimulatedRollbackError(RuntimeError):
    """Internal exception used to demonstrate PostgreSQL transaction rollback."""


def run_acid_rollback_demo(item_id: int, deduct_qty: float | Decimal = 1) -> dict[str, Any]:
    """
    Demonstrate an atomic PostgreSQL ROLLBACK on unf.items:
    1. Read stock before transaction.
    2. Inside a transaction, deduct deduct_qty and read the uncommitted stock.
    3. Raise an error to force PostgreSQL ROLLBACK.
    4. Read stock after rollback to prove no change persisted.
    """
    qty = _to_decimal(deduct_qty, "Deduct quantity")
    if qty <= 0:
        raise ValidationError("Deduct quantity must be greater than zero.")

    before_item = get_item_by_id(item_id)
    if not before_item:
        raise ValidationError(f"Item ID {item_id} not found.")
    stock_before = Decimal(str(before_item["stok"]))
    stock_during: Decimal | None = None

    try:
        with get_connection() as conn:
            with conn.transaction():
                with conn.cursor(row_factory=dict_row) as cur:
                    cur.execute(
                        "SELECT COALESCE(stok, 0) AS stok FROM items WHERE item_id = %s FOR UPDATE",
                        (item_id,),
                    )
                    cur.execute(
                        "UPDATE items SET stok = COALESCE(stok, 0) - %s WHERE item_id = %s RETURNING stok",
                        (qty, item_id),
                    )
                    stock_during = Decimal(str(cur.fetchone()["stok"]))
                    raise _SimulatedRollbackError("Simulated failure after stock deduction.")
    except _SimulatedRollbackError:
        pass

    after_item = get_item_by_id(item_id)
    stock_after = Decimal(str(after_item["stok"]))
    return {
        "item_id": item_id,
        "nama_item": before_item["nama_item"],
        "deduct_qty": qty,
        "stock_before": stock_before,
        "stock_during_tx": stock_during,
        "stock_after_rollback": stock_after,
        "rolled_back": stock_before == stock_after,
    }
