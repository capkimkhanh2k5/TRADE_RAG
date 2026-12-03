"""M5 PR contracts against an isolated repository double, never the live site.

The ERPNext mapper/ORM are doubles: these tests do not prove stock/GL posting.
"""
import copy
import hashlib
import inspect
import os
import types
import unittest
from unittest.mock import Mock, patch

from logistics_wizard.warehouse_engine import api as warehouse
from logistics_wizard.doctype.trade_warehouse_receipt import trade_warehouse_receipt as controller

try:
    from logistics_wizard.warehouse_engine import purchase_receipt as integration
except ImportError:
    integration = None


class Doc(types.SimpleNamespace):
    def get(self, key, default=None):
        return getattr(self, key, default)

    def as_dict(self):
        return {k: copy.deepcopy(v) for k, v in vars(self).items() if k != "repo"}

    def precision(self, field):
        return 9 if field == "conversion_factor" else 3

    def save(self):
        self.repo.writes.append(("save", self.doctype, self.name))
        self.repo.docs[(self.doctype, self.name)] = self.as_dict()
        return self

    def insert(self):
        self.name = "PR-NEW"
        self.repo.writes.append(("insert", self.doctype, self.name))
        self.repo.docs[(self.doctype, self.name)] = self.as_dict()
        return self


class Repository:
    def __init__(self):
        self.docs = {}
        self.writes = []
        self.locks = []
        self.denied = set()
        self.session = types.SimpleNamespace(user="warehouse@example.test")
        self.db = self
        self.commit = Mock(side_effect=AssertionError("No explicit commit allowed"))
        self.rollback = Mock(side_effect=AssertionError("No explicit rollback allowed"))
        self.put("Trade Case", "CASE", trade_type="Import", purchase_order="PO", company="CO", supplier="SUP")
        self.put("Trade Warehouse Receipt", "WH", trade_case="CASE", trade_type="Import",
                 purchase_receipt=None, receiving_status="COMPLETED", expected_qty=10,
                 received_qty=10, damaged_qty=0, inspected_at="2026-12-03 10:00:00")
        self.put("Purchase Order", "PO", docstatus=1, status="To Receive and Bill", company="CO",
                 supplier="SUP", per_received=0, items=[self.po_item()])

    def po_item(self, name="POI", item="ITEM", uom="Nos", factor=1):
        return Doc(name=name, parent="PO", item_code=item, uom=uom, stock_uom="Nos",
                   conversion_factor=factor, qty=10, received_qty=0, rate=23)

    def pr_item(self, **values):
        row = dict(name="PRI", item_code="ITEM", purchase_order="PO", purchase_order_item="POI",
                   received_qty=10, qty=10, rejected_qty=0, uom="Nos", stock_uom="Nos",
                   conversion_factor=1, stock_qty=10, received_stock_qty=10)
        row.update(values)
        return Doc(**row)

    def pr(self, name="PR", **values):
        row = dict(docstatus=0, company="CO", supplier="SUP", is_return=0, amended_from=None,
                   items=[self.pr_item()])
        row.update(values)
        self.put("Purchase Receipt", name, **row)
        return self.get_doc("Purchase Receipt", name)

    def put(self, doctype, name, **values):
        self.docs[(doctype, name)] = dict(doctype=doctype, name=name, **values)

    def get_doc(self, doctype, name, **kwargs):
        if kwargs.get("for_update"):
            self.locks.append((doctype, name))
        return Doc(repo=self, **copy.deepcopy(self.docs[(doctype, name)]))

    def exists(self, doctype, name):
        return doctype == "DocType" or (doctype, name) in self.docs

    def has_permission(self, doctype, ptype="read", doc=None, **kwargs):
        return (doctype, ptype) not in self.denied

    def throw(self, message, **kwargs):
        raise ValueError(message)

    def get_values(self, doctype, filters, fieldname, as_dict=False, pluck=False, **kwargs):
        if kwargs.get("for_update"):
            self.locks.append((doctype, "query"))
        return self.get_all(doctype, filters, fields=fieldname,
                            pluck=fieldname if pluck else None)

    def get_all(self, doctype, filters=None, fields=None, pluck=None, **kwargs):
        rows = []
        if doctype == "Purchase Receipt Item":
            for (dt, name), doc in self.docs.items():
                if dt == "Purchase Receipt":
                    rows.extend(dict(vars(item), parent=name, docstatus=doc["docstatus"])
                                for item in doc["items"])
        else:
            rows = [v for (dt, _), v in self.docs.items() if dt == doctype]
        def matches(row):
            for key, value in (filters or {}).items():
                actual = row.get(key)
                if isinstance(value, (list, tuple)):
                    op, operand = value
                    if op == "in" and actual not in operand:
                        return False
                    if op == "!=" and actual == operand:
                        return False
                elif actual != value:
                    return False
            return True
        rows = [row for row in rows if matches(row)]
        return [row[pluck] for row in rows] if pluck else [dict(row) for row in rows]


class TestPurchaseReceiptIntegration(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(integration, "Phase 2.2 integration service/API is missing")
        self.repo = Repository()
        self.patch = patch.object(integration, "frappe", self.repo)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.mapper = Mock(side_effect=self.mapped)
        self.mapping = patch.object(integration, "_map_purchase_order", self.mapper)
        self.mapping.start()
        self.addCleanup(self.mapping.stop)

    def mapped(self, po_name):
        po = self.repo.get_doc("Purchase Order", po_name)
        return Doc(repo=self.repo, doctype="Purchase Receipt", name=None, docstatus=0, company=po.company,
                   supplier=po.supplier, is_return=0, amended_from=None,
                   items=[self.repo.pr_item(item_code=r.item_code, purchase_order_item=r.name,
                                            uom=r.uom, conversion_factor=r.conversion_factor,
                                            qty=r.qty-r.received_qty, rate=r.rate) for r in po.items])

    def create(self):
        return integration.create_purchase_receipt_draft("WH")

    def link(self, name="PR"):
        return integration.link_purchase_receipt("WH", name)

    def verification(self):
        return integration.get_purchase_receipt_verification(self.repo.docs[("Trade Warehouse Receipt", "WH")])

    def assert_rejected(self, fn):
        before = copy.deepcopy(self.repo.docs)
        with self.assertRaises((ValueError, PermissionError, KeyError)):
            fn()
        self.assertEqual(self.repo.docs, before)
        self.assertEqual(self.repo.writes, [])

    def test_modules_are_from_worktree(self):
        root = os.path.dirname(os.path.dirname(__file__))
        for mod in (integration, warehouse, controller):
            self.assertTrue(os.path.normpath(mod.__file__).startswith(os.path.normpath(root) + os.sep))
            print("PR_SOURCE", mod.__spec__.origin,
                  hashlib.sha256(inspect.getsource(mod).encode()).hexdigest(), flush=True)

    def test_valid_import_maps_commercial_values_and_only_inserts_draft(self):
        result = self.create()
        self.assertTrue(result["success"])
        self.assertEqual(result["purchase_receipt"], "PR-NEW")
        pr = self.repo.docs[("Purchase Receipt", "PR-NEW")]
        self.assertEqual(pr["docstatus"], 0)
        self.assertEqual((pr["company"], pr["supplier"]), ("CO", "SUP"))
        self.assertEqual((pr["items"][0].rate, pr["items"][0].purchase_order_item), (23, "POI"))
        self.mapper.assert_called_once_with("PO")
        self.repo.commit.assert_not_called()
        self.assertIn(("Purchase Order", "PO"), self.repo.locks)

    def test_missing_or_invalid_po_fails_without_writes(self):
        for po in (None, "MISSING"):
            with self.subTest(po=po):
                self.repo.docs[("Trade Case", "CASE")]["purchase_order"] = po
                self.assert_rejected(self.create)

    def test_draft_cancelled_closed_held_and_fully_received_po_rejected(self):
        original = dict(self.repo.docs[("Purchase Order", "PO")])
        for changes in ({"docstatus": 0}, {"docstatus": 2}, {"status": "Closed"},
                        {"status": "On Hold"}, {"per_received": 100}):
            with self.subTest(changes=changes):
                self.repo.docs[("Purchase Order", "PO")] = dict(original, **changes)
                self.assert_rejected(self.create)

    def test_export_case_rejected(self):
        self.repo.docs[("Trade Case", "CASE")]["trade_type"] = "Export"
        self.assert_rejected(self.create)

    def test_case_warehouse_trade_type_mismatch_rejected(self):
        self.repo.docs[("Trade Warehouse Receipt", "WH")]["trade_type"] = "Export"
        self.assert_rejected(self.create)

    def test_company_missing_or_mismatched_rejected(self):
        for company in (None, "OTHER"):
            with self.subTest(company=company):
                self.repo.docs[("Trade Case", "CASE")]["company"] = company
                self.assert_rejected(self.create)

    def test_multiple_items_and_purchase_uoms_are_not_overwritten_by_header_total(self):
        self.repo.docs[("Trade Warehouse Receipt", "WH")]["received_qty"] = 999
        self.repo.docs[("Purchase Order", "PO")]["items"].append(self.repo.po_item("POI2", "ITEM2", "Box", 12))
        self.create()
        items = self.repo.docs[("Purchase Receipt", "PR-NEW")]["items"]
        self.assertEqual([r.qty for r in items], [10, 10])
        self.assertEqual([r.uom for r in items], ["Nos", "Box"])
        self.assertEqual([r.conversion_factor for r in items], [1, 12])

    def test_repeated_create_returns_linked_draft_without_second_insert(self):
        self.create()
        writes = list(self.repo.writes)
        result = self.create()
        self.assertTrue(result["reused"])
        self.assertEqual(self.repo.writes, writes)
        self.mapper.assert_called_once()

    def test_existing_unlinked_pr_requires_explicit_selection_even_for_one_candidate(self):
        self.repo.pr()
        result = self.create()
        self.assertFalse(result["success"])
        self.assertTrue(result["selection_required"])
        self.assertEqual(result["candidates"], ["PR"])
        self.assertEqual(self.repo.writes, [])

    def test_multiple_existing_prs_require_selection(self):
        self.repo.pr("PR1")
        self.repo.pr("PR2")
        self.assertEqual(set(self.create()["candidates"]), {"PR1", "PR2"})
        self.assertEqual(self.repo.writes, [])

    def test_explicit_link_verifies_case_po_company_and_po_item(self):
        self.repo.pr()
        self.assertTrue(self.link()["success"])
        self.assertEqual(self.repo.docs[("Trade Warehouse Receipt", "WH")]["purchase_receipt"], "PR")

    def test_unrelated_po_item_or_item_code_is_rejected(self):
        for changed in ({"purchase_order": "OTHER"}, {"purchase_order_item": "OTHER"},
                        {"item_code": "OTHER"}, {"purchase_order_item": None}):
            with self.subTest(changed=changed):
                self.repo.pr(items=[self.repo.pr_item(**changed)])
                self.assert_rejected(self.link)

    def test_multi_po_pr_rejected_even_with_one_matching_row(self):
        self.repo.pr(items=[self.repo.pr_item(), self.repo.pr_item(purchase_order="OTHER")])
        self.assert_rejected(self.link)

    def test_wrong_company_or_supplier_pr_rejected(self):
        for values in ({"company": "OTHER"}, {"supplier": "OTHER"}):
            with self.subTest(values=values):
                self.repo.pr(**values)
                self.assert_rejected(self.link)

    def test_cancelled_and_return_pr_cannot_be_linked(self):
        for values in ({"docstatus": 2}, {"is_return": 1}):
            with self.subTest(values=values):
                self.repo.pr(**values)
                self.assert_rejected(self.link)

    def test_pr_owned_by_another_case_or_receipt_rejected(self):
        self.repo.pr()
        for case in ("OTHER-CASE", "CASE"):
            with self.subTest(case=case):
                self.repo.put("Trade Warehouse Receipt", "WH2", trade_case=case, purchase_receipt="PR")
                self.assert_rejected(self.link)

    def test_shared_po_cases_do_not_get_arbitrary_link(self):
        self.repo.put("Trade Case", "CASE2", trade_type="Import", purchase_order="PO", company="CO")
        self.repo.pr()
        self.assertFalse(self.create()["success"])
        self.assertEqual(self.repo.writes, [])

    def test_draft_is_not_effective_and_submitted_is_effective(self):
        self.repo.pr()
        self.link()
        self.assertFalse(self.verification()["stock_receipt_effective"])
        self.repo.docs[("Purchase Receipt", "PR")]["docstatus"] = 1
        self.assertTrue(self.verification()["stock_receipt_effective"])

    def test_cancelled_after_link_is_no_longer_effective(self):
        self.repo.pr(docstatus=1)
        self.link()
        self.repo.docs[("Purchase Receipt", "PR")]["docstatus"] = 2
        self.assertFalse(self.verification()["stock_receipt_effective"])
        self.assertEqual(self.verification()["purchase_receipt_docstatus"], 2)

    def test_amendment_requires_cancelled_direct_predecessor_and_preserves_chain(self):
        self.repo.pr("PR-OLD", docstatus=2)
        self.repo.docs[("Trade Warehouse Receipt", "WH")]["purchase_receipt"] = "PR-OLD"
        self.repo.pr(amended_from="PR-OLD")
        self.link()
        self.assertEqual(self.repo.docs[("Purchase Receipt", "PR")]["amended_from"], "PR-OLD")
        self.assertFalse(self.verification()["stock_receipt_effective"])

    def test_other_pr_cannot_overwrite_active_partial_or_cancelled_link(self):
        for status in (0, 1, 2):
            with self.subTest(status=status):
                self.repo.pr("PR-OLD", docstatus=status)
                self.repo.docs[("Trade Warehouse Receipt", "WH")]["purchase_receipt"] = "PR-OLD"
                self.repo.pr()
                self.assert_rejected(self.link)

    def test_no_permissions_for_create_or_link(self):
        for denied in (("Trade Warehouse Receipt", "write"), ("Trade Case", "read"),
                       ("Purchase Order", "read"), ("Purchase Receipt", "create")):
            with self.subTest(denied=denied):
                self.repo.denied = {denied}
                self.assert_rejected(self.create)
        self.repo.pr()
        self.repo.denied = {("Purchase Receipt", "read")}
        self.assert_rejected(self.link)

    def test_guest_is_denied_even_if_permission_double_would_allow(self):
        self.repo.session.user = "Guest"
        self.assert_rejected(self.create)
        self.repo.pr()
        self.assert_rejected(self.link)

    def test_repeat_link_is_idempotent_without_commit(self):
        self.repo.pr()
        self.link()
        writes = list(self.repo.writes)
        self.link()
        self.assertEqual(self.repo.writes, writes)
        self.repo.commit.assert_not_called()

    def test_submit_hook_only_checks_explicit_link_and_is_idempotent(self):
        pr = self.repo.pr(docstatus=1)
        self.link()
        writes = list(self.repo.writes)
        integration.on_purchase_receipt_submit(pr)
        integration.on_purchase_receipt_submit(pr)
        self.assertEqual(self.repo.writes, writes)

    def test_submit_hook_no_auto_backfill_for_unlinked_or_shared_po(self):
        pr = self.repo.pr(docstatus=1)
        integration.on_purchase_receipt_submit(pr)
        self.assertEqual(self.repo.writes, [])

    def test_submit_hook_rejects_edited_po_or_duplicate_explicit_claims(self):
        pr = self.repo.pr(docstatus=1)
        self.repo.docs[("Trade Warehouse Receipt", "WH")]["purchase_receipt"] = "PR"
        pr.items[0].purchase_order = "OTHER"
        self.assert_rejected(lambda: integration.on_purchase_receipt_submit(pr))
        pr.items[0].purchase_order = "PO"
        self.repo.put("Trade Warehouse Receipt", "WH2", trade_case="CASE2", purchase_receipt="PR")
        self.assert_rejected(lambda: integration.on_purchase_receipt_submit(pr))

    def test_sync_requires_submitted_pr_and_explicit_matching_stock_uom(self):
        self.repo.pr()
        self.link()
        self.repo.writes.clear()
        self.assert_rejected(lambda: integration.sync_warehouse_inspection_from_purchase_receipt("WH", "Nos"))
        self.repo.docs[("Purchase Receipt", "PR")]["docstatus"] = 1
        self.assert_rejected(lambda: integration.sync_warehouse_inspection_from_purchase_receipt("WH", "Box"))

    def test_sync_converts_rows_to_single_declared_stock_uom_without_double_count(self):
        self.repo.docs[("Purchase Order", "PO")]["items"][0].uom = "Box"
        self.repo.docs[("Purchase Order", "PO")]["items"][0].conversion_factor = 12
        self.repo.pr(docstatus=1, items=[self.repo.pr_item(uom="Box", conversion_factor=12,
                     qty=2, received_qty=2, stock_qty=24, received_stock_qty=24)])
        self.link()
        with patch.object(warehouse, "record_warehouse_inspection", return_value={"success": True}) as record:
            for _ in range(2):
                integration.sync_warehouse_inspection_from_purchase_receipt("WH", "Nos")
            self.assertEqual(record.call_args.kwargs["received_qty"], 24)
            self.assertEqual(record.call_count, 2)

    def test_mixed_stock_uom_sync_rejected(self):
        self.repo.docs[("Purchase Order", "PO")]["items"].append(self.repo.po_item("POI2", "ITEM2", "Kg"))
        self.repo.docs[("Purchase Order", "PO")]["items"][1].stock_uom = "Kg"
        self.repo.pr(docstatus=1, items=[self.repo.pr_item(), self.repo.pr_item(
            item_code="ITEM2", purchase_order_item="POI2", uom="Kg", stock_uom="Kg")])
        self.link()
        self.repo.writes.clear()
        self.assert_rejected(lambda: integration.sync_warehouse_inspection_from_purchase_receipt("WH", "Nos"))

    def test_rejected_is_not_assumed_damaged_and_existing_damage_is_not_erased(self):
        for rejected, damaged in ((2, 0), (0, 2)):
            with self.subTest(rejected=rejected, damaged=damaged):
                self.repo.pr(docstatus=1, items=[self.repo.pr_item(qty=10-rejected, rejected_qty=rejected)])
                self.repo.docs[("Trade Warehouse Receipt", "WH")].update(purchase_receipt="PR", damaged_qty=damaged)
                self.assert_rejected(lambda: integration.sync_warehouse_inspection_from_purchase_receipt("WH", "Nos"))

    def test_summary_separates_inspection_completed_from_effective_stock(self):
        self.repo.pr()
        self.link()
        with patch.object(warehouse, "is_frappe_db_ready", return_value=True), \
             patch.object(warehouse, "_fetch_latest_receipt", return_value=self.repo.docs[("Trade Warehouse Receipt", "WH")]):
            summary = warehouse.get_case_warehouse_status("CASE")
        self.assertTrue(summary["inspection_completed"])
        self.assertFalse(summary["stock_receipt_effective"])

    def test_decimal_quantity_sum_uses_erpnext_field_precision(self):
        self.repo.pr(docstatus=1, items=[self.repo.pr_item(qty=.1, received_qty=.1, stock_qty=.1, received_stock_qty=.1),
                                      self.repo.pr_item(qty=.2, received_qty=.2, stock_qty=.2, received_stock_qty=.2)])
        self.link()
        with patch.object(warehouse, "record_warehouse_inspection", return_value={"success": True}) as record:
            integration.sync_warehouse_inspection_from_purchase_receipt("WH", "Nos")
            self.assertEqual(record.call_args.kwargs["received_qty"], .3)

    def test_hook_wrapper_does_not_swallow_validation_errors(self):
        pr = self.repo.pr(docstatus=1)
        self.repo.docs[("Trade Warehouse Receipt", "WH")]["purchase_receipt"] = "PR"
        pr.company = "OTHER"
        with patch.object(warehouse, "is_frappe_db_ready", return_value=True):
            self.assert_rejected(lambda: warehouse.on_purchase_receipt_submit(pr))

    def test_unlinked_warehouse_records_do_not_claim_unsaved_mapped_pr(self):
        self.repo.put("Trade Warehouse Receipt", "WH2", trade_case="CASE", purchase_receipt=None)
        self.assertTrue(self.create()["success"])

    def test_amendment_cannot_be_stolen_from_another_case(self):
        self.repo.pr("PR-OLD", docstatus=2)
        self.repo.put("Trade Warehouse Receipt", "WH2", trade_case="OTHER-CASE", purchase_receipt="PR-OLD")
        self.repo.pr(amended_from="PR-OLD")
        self.assert_rejected(self.link)

    def test_direct_controller_link_requires_permission_even_with_ignore_flag(self):
        self.repo.pr()
        wh = self.repo.get_doc("Trade Warehouse Receipt", "WH")
        wh.purchase_receipt = "PR"
        wh.flags = Doc(ignore_permissions=True)
        wh.get_doc_before_save = lambda: Doc(purchase_receipt=None, trade_case="CASE", trade_type="Import")
        wh.is_new = lambda: False
        self.repo.denied = {("Trade Warehouse Receipt", "write")}
        receipt_doc = controller.TradeWarehouseReceipt(wh.as_dict())
        with patch.object(controller, "frappe", self.repo):
            self.assert_rejected(receipt_doc.validate)

    def test_direct_controller_cannot_transfer_linked_receipt_to_same_po_other_case(self):
        self.repo.pr()
        wh = self.repo.get_doc("Trade Warehouse Receipt", "WH")
        wh.purchase_receipt = "PR"
        wh.get_doc_before_save = lambda: Doc(purchase_receipt="PR", trade_case="OTHER-CASE", trade_type="Import")
        wh.is_new = lambda: False
        self.assert_rejected(lambda: integration.validate_receipt_link(wh))

    def test_direct_controller_link_replacement_and_clear_are_guarded(self):
        self.repo.pr()
        self.repo.pr("PR-OLD", docstatus=1)
        wh = self.repo.get_doc("Trade Warehouse Receipt", "WH")
        wh.get_doc_before_save = lambda: Doc(purchase_receipt="PR-OLD", trade_case="CASE", trade_type="Import")
        wh.is_new = lambda: False
        for value in ("PR", None):
            with self.subTest(value=value):
                wh.purchase_receipt = value
                self.assert_rejected(lambda: integration.validate_receipt_link(wh))

    def test_mapper_failure_leaves_link_untouched_and_does_not_commit(self):
        self.mapper.side_effect = ValueError("Standard mapper validation")
        self.assert_rejected(self.create)
        self.repo.commit.assert_not_called()

    def test_read_only_verification_never_writes_and_fails_closed(self):
        self.repo.pr(docstatus=1)
        self.repo.docs[("Trade Warehouse Receipt", "WH")]["purchase_receipt"] = "PR"
        self.repo.denied = {("Purchase Receipt", "read")}
        self.assertEqual(self.verification()["purchase_receipt_verification"], "UNVERIFIED")
        self.assertFalse(self.verification()["stock_receipt_effective"])
        self.assertEqual(self.repo.writes, [])
        self.repo.commit.assert_not_called()

    def test_sync_returns_actual_inspection_discrepancy_for_partial_and_excess(self):
        for qty, expected_missing in ((8, 2), (12, 0)):
            with self.subTest(qty=qty):
                self.repo.pr(docstatus=1, items=[self.repo.pr_item(qty=qty, received_qty=qty,
                    stock_qty=qty, received_stock_qty=qty)])
                self.repo.docs[("Trade Warehouse Receipt", "WH")]["purchase_receipt"] = "PR"
                warehouse.in_memory_warehouse_store.reset()
                warehouse.in_memory_warehouse_store.save(self.repo.docs[("Trade Warehouse Receipt", "WH")].copy())
                with patch.object(warehouse, "is_frappe_db_ready", return_value=False):
                    result = integration.sync_warehouse_inspection_from_purchase_receipt("WH", "Nos")
                    again = integration.sync_warehouse_inspection_from_purchase_receipt("WH", "Nos")
                self.assertTrue(result["success"])
                self.assertEqual(result["receiving_status"], "DISCREPANCY")
                self.assertEqual(result["missing_qty"], expected_missing)
                self.assertEqual(again["received_qty"], qty)
        warehouse.in_memory_warehouse_store.reset()

    def test_runtime_precision_prevents_float_artifact_without_new_tolerance(self):
        doc = controller.TradeWarehouseReceipt(dict(expected_qty=.1+.2, received_qty=.3,
                    damaged_qty=0, receiving_status="INSPECTING"))
        doc.precision = lambda field: 3
        doc.validate()
        self.assertEqual(doc.discrepancy_alert, 0)
        self.assertEqual(doc.missing_qty, 0)
        doc.expected_qty = 1.0004
        doc.received_qty = 1
        doc.precision = lambda field: 4
        doc.validate()
        self.assertEqual(doc.discrepancy_alert, 1)
        self.assertEqual(doc.missing_qty, .0004)

    def test_partial_po_uses_mapper_outstanding_qty_without_allocating_header_count(self):
        self.repo.docs[("Purchase Order", "PO")]["items"][0].received_qty = 4
        self.repo.docs[("Trade Warehouse Receipt", "WH")]["received_qty"] = 999
        self.create()
        self.assertEqual(self.repo.docs[("Purchase Receipt", "PR-NEW")]["items"][0].qty, 6)

    def test_no_database_never_falls_back_to_fake_pr(self):
        with patch.object(integration, "frappe", None):
            self.assert_rejected(self.create)

    def test_submitted_existing_link_is_reused_without_creating_another_draft(self):
        self.repo.pr(docstatus=1)
        self.repo.docs[("Trade Warehouse Receipt", "WH")]["purchase_receipt"] = "PR"
        result = self.create()
        self.assertTrue(result["reused"])
        self.assertTrue(result["stock_receipt_effective"])
        self.assertEqual(self.repo.writes, [])
        self.mapper.assert_not_called()

    def test_inspection_decimal_accepted_and_excess_have_no_subtraction_artifact(self):
        warehouse.in_memory_warehouse_store.reset()
        warehouse.in_memory_warehouse_store.save(dict(name="WH-DEC", trade_case="CASE", expected_qty=.3))
        with patch.object(warehouse, "is_frappe_db_ready", return_value=False):
            result = warehouse.record_warehouse_inspection("WH-DEC", .3, damaged_qty=.1)
        self.assertEqual(result["accepted_qty"], .2)
        self.assertEqual(result["excess_qty"], 0)
        warehouse.in_memory_warehouse_store.reset()

    def test_mutations_use_current_read_locks_but_verification_uses_no_locks(self):
        self.create()
        self.assertIn(("Trade Warehouse Receipt", "WH"), self.repo.locks)
        self.assertIn(("Purchase Receipt Item", "query"), self.repo.locks)
        self.repo.locks.clear()
        self.verification()
        self.assertEqual(self.repo.locks, [])

    def test_runtime_rounding_is_delegated_to_frappe_instead_of_new_rounding_policy(self):
        configured_rounding = Mock(side_effect=[1.234, 1.234])
        with patch.object(controller, "_erp_flt", configured_rounding):
            self.assertEqual(controller.warehouse_quantity_difference(1.2345, 1.2344, 3), 0)
        self.assertEqual(configured_rounding.call_args_list[0].args, (1.2345, 3))


if __name__ == "__main__":
    unittest.main()
