import logging
from decimal import Decimal

import pandas as pd
import streamlit as st

from database import check_database_connection
from services import (
    InsufficientStockError,
    ValidationError,
    create_item,
    get_dashboard_metrics,
    get_inventory_by_category,
    get_inventory_summary_by_uom,
    get_item_by_id,
    get_item_filter_options,
    get_low_stock_items,
    get_schema_overview,
    get_stock_status_report,
    list_items,
    list_suppliers,
    process_sale,
    run_acid_rollback_demo,
    update_item_uom,
)

logging.basicConfig(level=logging.INFO)

st.set_page_config(
    page_title="Koperasi Inventory Management",
    page_icon="📦",
    layout="wide",
)

if "cart" not in st.session_state:
    st.session_state["cart"] = []
if "sales_history" not in st.session_state:
    st.session_state["sales_history"] = []


def _format_idr(value: Decimal | float | int) -> str:
    return f"Rp {float(value):,.0f}"


# ---------------------------------------------------------------------------
# Sidebar Navigation & DB Status
# ---------------------------------------------------------------------------
st.sidebar.title("Koperasi Inventory")
st.sidebar.caption("Lanud Abdulrachman Saleh")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Item Registry",
        "Mitra & Suppliers",
        "Point of Sale",
        "Transactions",
        "Schema & ACID Lab",
        "Audit Trail",
    ],
)

st.sidebar.divider()
try:
    db_info = check_database_connection()
    st.sidebar.success(f"Connected: `{db_info['database']}` (`{db_info['schema']}`)")
except Exception as exc:
    st.sidebar.error("Database disconnected")
    st.error("Could not connect to PostgreSQL. Check `.env` and database server status.")
    st.code(str(exc))
    st.stop()


# ---------------------------------------------------------------------------
# 1. Dashboard
# ---------------------------------------------------------------------------
if page == "Dashboard":
    st.title("Inventory Dashboard")
    st.caption("Live metrics from PostgreSQL (`unf.items` and `unf.suppliers`).")

    metrics = get_dashboard_metrics()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Products", f"{metrics['total_items']:,}")
    c2.metric("Total Stock Units", f"{float(metrics['total_stock_units']):,.0f}")
    c3.metric("Low-Stock Alerts", f"{metrics['low_stock_count']:,}")
    c4.metric("Total Suppliers", f"{metrics['total_suppliers']:,}")

    c5, c6, c7 = st.columns(3)
    c5.metric("Out of Stock", f"{metrics['out_of_stock_count']:,}")
    c6.metric("Inventory Cost Value", _format_idr(metrics["total_cost_value"]))
    c7.metric("Inventory Retail Value", _format_idr(metrics["total_retail_value"]))

    st.divider()
    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.subheader("Low-Stock Alerts")
        low_items = get_low_stock_items(limit=25)
        if low_items:
            st.dataframe(pd.DataFrame(low_items), use_container_width=True, hide_index=True)
        else:
            st.info("No items are currently at or below minimum stock.")

    with col_right:
        st.subheader("Inventory by Category")
        cat_rows = get_inventory_by_category()
        if cat_rows:
            df_cat = pd.DataFrame(cat_rows)
            st.dataframe(df_cat, use_container_width=True, hide_index=True)
        else:
            st.info("No category data available.")

    st.divider()
    st.subheader("Recent Session Transactions")
    if st.session_state["sales_history"]:
        recent = [
            {
                "timestamp": s["timestamp"],
                "items_count": len(s["lines"]),
                "total_amount": float(s["total_amount"]),
                "note": s["note"],
            }
            for s in reversed(st.session_state["sales_history"][-10:])
        ]
        st.dataframe(pd.DataFrame(recent), use_container_width=True, hide_index=True)
    else:
        st.caption("No sales recorded in this session yet.")


# ---------------------------------------------------------------------------
# 2. Item Registry
# ---------------------------------------------------------------------------
elif page == "Item Registry":
    st.title("Item Registry")
    tab_items, tab_register, tab_uom, tab_suppliers = st.tabs(
        ["Product Catalog", "Register New Item", "Update Unit (UOM)", "Suppliers"]
    )

    with tab_items:
        opts = get_item_filter_options()
        f1, f2, f3, f4 = st.columns([3, 2, 2, 1])
        search_q = f1.text_input("Search (name, code, barcode, brand)", placeholder="e.g. beras, indomie, 899...")
        jenis_filter = f2.selectbox("Category (jenis)", ["All"] + opts["categories"])
        satuan_filter = f3.selectbox("Unit (satuan)", ["All"] + opts["units"])
        low_only = f4.checkbox("Low stock only")

        items = list_items(
            search=search_q,
            jenis=jenis_filter,
            satuan=satuan_filter,
            low_stock_only=low_only,
        )
        st.caption(f"Showing {len(items)} item(s)")
        if items:
            df_items = pd.DataFrame(items)
            st.dataframe(df_items, use_container_width=True, hide_index=True)

            with st.expander("Inspect Item Details"):
                item_map = {f"{r['item_id']} - {r['nama_item']}": r["item_id"] for r in items}
                selected_label = st.selectbox("Select item", list(item_map.keys()))
                detail = get_item_by_id(item_map[selected_label])
                if detail:
                    st.json(detail)
        else:
            st.info("No matching items found.")

    with tab_register:
        st.subheader("Register New Product")
        with st.form("register_item_form", clear_on_submit=True):
            r1, r2 = st.columns(2)
            nama_item = r1.text_input("Item Name (nama_item)*")
            satuan = r2.text_input("Unit of Measurement (satuan)*", placeholder="e.g. PCS, KG, BOX")
            r3, r4, r5 = st.columns(3)
            kode_item = r3.text_input("Item Code (kode_item)")
            barcode = r4.text_input("Barcode")
            jenis = r5.text_input("Category (jenis)")
            r6, r7 = st.columns(2)
            merek = r6.text_input("Brand (merek)")
            rak = r7.text_input("Rack / Location (rak)")
            r8, r9, r10, r11 = st.columns(4)
            stok = r8.number_input("Initial Stock", min_value=0.0, value=0.0, step=1.0)
            stok_min = r9.number_input("Min Stock", min_value=0.0, value=0.0, step=1.0)
            harga_pokok = r10.number_input("Cost Price (harga_pokok)", min_value=0.0, value=0.0, step=500.0)
            harga_jual = r11.number_input("Selling Price (harga_jual)", min_value=0.0, value=0.0, step=500.0)

            submitted = st.form_submit_button("Register Item")
            if submitted:
                try:
                    created = create_item(
                        nama_item=nama_item,
                        satuan=satuan,
                        stok=stok,
                        harga_pokok=harga_pokok,
                        harga_jual=harga_jual,
                        stok_min=stok_min,
                        kode_item=kode_item,
                        barcode=barcode,
                        jenis=jenis,
                        merek=merek,
                        rak=rak,
                    )
                    st.success(f"Registered item #{created['item_id']}: {created['nama_item']} ({created['satuan']})")
                except ValidationError as exc:
                    st.error(str(exc))
                except Exception as exc:
                    st.error(f"Database error: {exc}")

    with tab_uom:
        st.subheader("Update Item Unit of Measurement")
        all_items = list_items(limit=500)
        if all_items:
            uom_map = {f"{r['item_id']} - {r['nama_item']} (current: {r['satuan'] or '-'})": r for r in all_items}
            chosen = st.selectbox("Select item to update", list(uom_map.keys()))
            new_satuan = st.text_input("New Unit (satuan)", value=uom_map[chosen]["satuan"] or "")
            if st.button("Update Unit"):
                try:
                    res = update_item_uom(uom_map[chosen]["item_id"], new_satuan)
                    st.success(f"Updated #{res['item_id']} ({res['nama_item']}) unit to '{res['satuan']}'.")
                except ValidationError as exc:
                    st.error(str(exc))
                except Exception as exc:
                    st.error(f"Database error: {exc}")

    with tab_suppliers:
        st.subheader("Suppliers Directory")
        sup_search = st.text_input("Search suppliers (name, code, city)")
        suppliers = list_suppliers(search=sup_search)
        st.caption(f"Showing {len(suppliers)} supplier(s)")
        if suppliers:
            st.dataframe(pd.DataFrame(suppliers), use_container_width=True, hide_index=True)
        else:
            st.info("No suppliers found.")


# ---------------------------------------------------------------------------
# 3. Mitra & Suppliers
# ---------------------------------------------------------------------------
elif page == "Mitra & Suppliers":
    st.title("Mitra & Suppliers")
    st.caption("Supplier directory backed by `unf.suppliers`.")
    sup_search = st.text_input("Search suppliers (name, code, city)")
    suppliers = list_suppliers(search=sup_search)
    st.caption(f"Showing {len(suppliers)} supplier(s)")
    if suppliers:
        st.dataframe(pd.DataFrame(suppliers), use_container_width=True, hide_index=True)
    else:
        st.info("No suppliers found.")


# ---------------------------------------------------------------------------
# 4. Point of Sale (POS)
# ---------------------------------------------------------------------------
elif page == "Point of Sale":
    st.title("Point of Sale (POS)")
    st.caption("Transactional sales workflow: validates stock and updates `unf.items` atomically.")

    pos_items = list_items(limit=500)
    if not pos_items:
        st.warning("No items available in database.")
        st.stop()

    col_select, col_cart = st.columns([1, 1])

    with col_select:
        st.subheader("Add Item to Cart")
        search_pos = st.text_input("Filter product", placeholder="Type product name or code...")
        filtered_pos = [
            r for r in pos_items
            if not search_pos.strip()
            or search_pos.strip().lower() in r["nama_item"].lower()
            or search_pos.strip().lower() in (r["kode_item"] or "").lower()
        ]

        if not filtered_pos:
            st.info("No products match your filter.")
        else:
            options = {
                f"{r['nama_item']} | Stock: {float(r['stok']):g} {r['satuan'] or ''} | {_format_idr(r['harga_jual'])}": r
                for r in filtered_pos
            }
            selected_key = st.selectbox("Product", list(options.keys()))
            item = options[selected_key]

            st.write(f"**Unit (satuan):** `{item['satuan'] or '-'}` · **Available:** `{float(item['stok']):g}` · **Price:** `{_format_idr(item['harga_jual'])}`")
            qty = st.number_input("Quantity", min_value=1.0, value=1.0, step=1.0)

            if st.button("Add to Cart", type="secondary"):
                existing_ids = {c["item_id"] for c in st.session_state["cart"]}
                if item["item_id"] in existing_ids:
                    st.warning("Item is already in the cart. Remove it first to change quantity.")
                elif Decimal(str(qty)) > Decimal(str(item["stok"])):
                    st.error(f"Requested quantity ({qty}) exceeds available stock ({float(item['stok']):g}).")
                else:
                    st.session_state["cart"].append(
                        {
                            "item_id": item["item_id"],
                            "nama_item": item["nama_item"],
                            "satuan": item["satuan"] or "",
                            "unit_price": Decimal(str(item["harga_jual"])),
                            "quantity": Decimal(str(qty)),
                            "subtotal": Decimal(str(item["harga_jual"])) * Decimal(str(qty)),
                        }
                    )
                    st.rerun()

    with col_cart:
        st.subheader("Current Cart")
        cart = st.session_state["cart"]
        if not cart:
            st.info("Cart is empty.")
        else:
            cart_df = pd.DataFrame(
                [
                    {
                        "Item": c["nama_item"],
                        "Unit": c["satuan"] or "-",
                        "Qty": float(c["quantity"]),
                        "Price": float(c["unit_price"]),
                        "Subtotal": float(c["subtotal"]),
                    }
                    for c in cart
                ]
            )
            st.dataframe(cart_df, use_container_width=True, hide_index=True)

            total = sum((c["subtotal"] for c in cart), Decimal("0"))
            st.metric("Total Price", _format_idr(total))
            note = st.text_input("Transaction Note (optional)")

            b1, b2 = st.columns(2)
            if b1.button("Confirm Sale", type="primary"):
                try:
                    payload = [
                        {
                            "item_id": c["item_id"],
                            "quantity": c["quantity"],
                            "expected_satuan": c["satuan"],
                        }
                        for c in cart
                    ]
                    receipt = process_sale(payload, note=note)
                    st.session_state["sales_history"].append(receipt)
                    st.session_state["cart"] = []
                    st.success(f"Sale confirmed! Total: {_format_idr(receipt['total_amount'])}")
                    st.dataframe(pd.DataFrame(receipt["lines"]), use_container_width=True, hide_index=True)
                except (ValidationError, InsufficientStockError) as exc:
                    st.error(f"Sale rejected (rolled back): {exc}")
                except Exception as exc:
                    st.error(f"Transaction failed (rolled back): {exc}")

            if b2.button("Clear Cart"):
                st.session_state["cart"] = []
                st.rerun()


# ---------------------------------------------------------------------------
# 5. Transactions
# ---------------------------------------------------------------------------
elif page == "Transactions":
    st.title("Transactions")
    st.warning(
        "Session-only log: `koperasidb` (`unf.items`, `unf.suppliers`) does not include a persistent sales table. "
        "Stock deductions from POS are persisted in `unf.items`, while sale receipts below are held in the current Streamlit session."
    )
    if st.session_state["sales_history"]:
        for idx, sale in enumerate(reversed(st.session_state["sales_history"]), start=1):
            with st.expander(f"Sale #{idx} · {sale['timestamp']} · {_format_idr(sale['total_amount'])}", expanded=(idx == 1)):
                if sale["note"]:
                    st.write("Note:", sale["note"])
                st.dataframe(pd.DataFrame(sale["lines"]), use_container_width=True, hide_index=True)
    else:
        st.info("No sales recorded in this session yet. Process a sale in Point of Sale to see it here.")


# ---------------------------------------------------------------------------
# 6. Schema & ACID Lab
# ---------------------------------------------------------------------------
elif page == "Schema & ACID Lab":
    st.title("Schema & ACID Lab")
    st.caption("Live PostgreSQL schema inspection and interactive ACID transaction demonstrations.")

    st.subheader("1. Live PostgreSQL Schema Inspection")
    schema_rows = get_schema_overview()
    st.dataframe(pd.DataFrame(schema_rows), use_container_width=True, hide_index=True)
    st.info(
        "Relationship to Original Report: The normalized 11-table schema from the database report is not present in `koperasidb`. "
        "This prototype operates directly on the existing `unf.items` and `unf.suppliers` tables without destructive migrations."
    )

    st.divider()
    st.subheader("2. Interactive ACID Rollback Demonstration")
    st.write(
        "This test opens a real PostgreSQL transaction (`BEGIN`), deducts stock from `unf.items`, "
        "reads the uncommitted value, then intentionally raises an error to trigger `ROLLBACK`."
    )
    lab_items = [r for r in list_items(limit=100) if float(r["stok"]) >= 1]
    if lab_items:
        lab_map = {f"{r['item_id']} - {r['nama_item']} (stok: {float(r['stok']):g})": r["item_id"] for r in lab_items}
        chosen_label = st.selectbox("Select item for rollback test", list(lab_map.keys()))
        if st.button("Run Simulated Failure & Rollback"):
            res = run_acid_rollback_demo(lab_map[chosen_label], deduct_qty=1)
            c1, c2, c3 = st.columns(3)
            c1.metric("Stock Before TX", f"{float(res['stock_before']):g}")
            c2.metric("Uncommitted Stock (In TX)", f"{float(res['stock_during_tx']):g}")
            c3.metric("Stock After ROLLBACK", f"{float(res['stock_after_rollback']):g}")
            if res["rolled_back"]:
                st.success("ROLLBACK verified: PostgreSQL restored the exact original stock.")
            else:
                st.error("Rollback verification failed.")


# ---------------------------------------------------------------------------
# 7. Audit Trail
# ---------------------------------------------------------------------------
elif page == "Audit Trail":
    st.title("Audit Trail & Inventory Reports")
    st.caption("Live stock status, valuation, and unit summaries from `unf.items`.")
    tab_stock, tab_uom = st.tabs(["Stock Status & Valuation", "Summary by Unit (UOM)"])

    with tab_stock:
        report = get_stock_status_report()
        if report:
            st.dataframe(pd.DataFrame(report), use_container_width=True, hide_index=True)
        else:
            st.info("No items in database.")

    with tab_uom:
        uom_summary = get_inventory_summary_by_uom()
        if uom_summary:
            st.dataframe(pd.DataFrame(uom_summary), use_container_width=True, hide_index=True)
