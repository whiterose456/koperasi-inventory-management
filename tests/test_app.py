import unittest
from decimal import Decimal

from database import check_database_connection, get_connection
from services import (
    InsufficientStockError,
    ValidationError,
    get_dashboard_metrics,
    get_inventory_by_category,
    get_inventory_summary_by_uom,
    get_item_by_id,
    get_low_stock_items,
    get_schema_overview,
    get_stock_status_report,
    list_items,
    list_suppliers,
    process_sale,
    run_acid_rollback_demo,
)


class TestKoperasiInventory(unittest.TestCase):
    def test_database_connection(self):
        info = check_database_connection()
        self.assertEqual(info["database"], "koperasidb")
        self.assertEqual(info["schema"], "unf")
        self.assertIn("items", info["tables"])
        self.assertIn("suppliers", info["tables"])

    def test_dashboard_metrics(self):
        metrics = get_dashboard_metrics()
        self.assertGreater(metrics["total_items"], 0)
        self.assertGreater(metrics["total_suppliers"], 0)
        self.assertIsInstance(get_low_stock_items(limit=5), list)
        self.assertIsInstance(get_inventory_by_category(), list)

    def test_product_and_supplier_retrieval(self):
        items = list_items(limit=10)
        self.assertGreater(len(items), 0)
        first = get_item_by_id(items[0]["item_id"])
        self.assertIsNotNone(first)
        self.assertEqual(first["item_id"], items[0]["item_id"])

        suppliers = list_suppliers(limit=10)
        self.assertGreater(len(suppliers), 0)

    def test_pos_validation_errors(self):
        with self.assertRaises(ValidationError):
            process_sale([])
        with self.assertRaises(ValidationError):
            process_sale([{"item_id": 1, "quantity": 0}])
        with self.assertRaises(ValidationError):
            process_sale([{"item_id": 1, "quantity": -2}])

    def test_pos_insufficient_stock_and_rollback(self):
        # Find two items with positive stock
        items = [r for r in list_items(limit=100) if Decimal(str(r["stok"])) >= 2]
        self.assertGreaterEqual(len(items), 2, "Need at least 2 items with stok >= 2 for rollback test")
        item_a, item_b = items[0], items[1]
        orig_a = Decimal(str(item_a["stok"]))
        orig_b = Decimal(str(item_b["stok"]))

        # Request valid qty for item_a, but excessive qty for item_b -> must roll back item_a!
        with self.assertRaises(InsufficientStockError):
            process_sale(
                [
                    {"item_id": item_a["item_id"], "quantity": 1, "expected_satuan": item_a["satuan"] or ""},
                    {"item_id": item_b["item_id"], "quantity": orig_b + 9999, "expected_satuan": item_b["satuan"] or ""},
                ]
            )

        after_a = Decimal(str(get_item_by_id(item_a["item_id"])["stok"]))
        after_b = Decimal(str(get_item_by_id(item_b["item_id"])["stok"]))
        self.assertEqual(after_a, orig_a, "Item A stock should be unchanged after rollback")
        self.assertEqual(after_b, orig_b, "Item B stock should be unchanged after rollback")

    def test_pos_sale_and_restore(self):
        items = [r for r in list_items(limit=50) if Decimal(str(r["stok"])) >= 2]
        self.assertGreater(len(items), 0)
        item = items[0]
        orig_stok = Decimal(str(item["stok"]))

        receipt = process_sale(
            [{"item_id": item["item_id"], "quantity": 1, "expected_satuan": item["satuan"] or ""}],
            note="automated test",
        )
        self.assertEqual(len(receipt["lines"]), 1)
        self.assertEqual(receipt["lines"][0]["remaining_stock"], orig_stok - 1)

        # Restore original stock so demo data stays clean
        with get_connection() as conn:
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute("UPDATE items SET stok = %s WHERE item_id = %s", (orig_stok, item["item_id"]))

    def test_uom_validation_in_pos(self):
        items = [r for r in list_items(limit=50) if Decimal(str(r["stok"])) >= 1]
        item = items[0]
        with self.assertRaises(ValidationError):
            process_sale(
                [{"item_id": item["item_id"], "quantity": 1, "expected_satuan": "__WRONG_UNIT__"}]
            )

    def test_reports(self):
        report = get_stock_status_report()
        self.assertGreater(len(report), 0)
        self.assertIn("stock_status", report[0])
        uom_summary = get_inventory_summary_by_uom()
        self.assertGreater(len(uom_summary), 0)

    def test_schema_overview_and_acid_rollback_demo(self):
        overview = get_schema_overview()
        tables = {(r["schema"], r["table"]) for r in overview}
        self.assertIn(("unf", "items"), tables)
        self.assertIn(("unf", "suppliers"), tables)

        items = [r for r in list_items(limit=50) if Decimal(str(r["stok"])) >= 1]
        res = run_acid_rollback_demo(items[0]["item_id"], deduct_qty=1)
        self.assertTrue(res["rolled_back"])
        self.assertEqual(res["stock_before"], res["stock_after_rollback"])
        self.assertEqual(res["stock_during_tx"], res["stock_before"] - 1)


if __name__ == "__main__":
    unittest.main()
