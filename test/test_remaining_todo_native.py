"""Targeted remaining TODO checks on existing QA data; every mutation rolls back."""
import os
import unittest
import frappe
from logistics_wizard import api, stage_gate
from logistics_wizard.exception_engine import operations as m6

class RemainingTodoNative(unittest.TestCase):
    def tearDown(self):
        frappe.db.rollback()

    def test_critical_export_blocks_native_stage_change(self):
        doc=frappe.get_doc('Trade Case',os.environ.get('QA_ACTIVE_EXPORT_CASE','EXP-2026-0003'))
        self.assertEqual(m6.health(doc.name)['status'],'Critical')
        doc.current_stage='Booking'
        with self.assertRaises(frappe.ValidationError):doc.save()
        doc.reload()
        response=api.close_trade_case(doc.name)
        self.assertFalse(response['success'])
        self.assertTrue(any('Critical Export' in r for r in response['reasons']))

    def test_critical_export_still_allows_remedial_edits(self):
        doc=frappe.get_doc('Trade Case',os.environ.get('QA_ACTIVE_EXPORT_CASE','EXP-2026-0003'))
        doc.closing_notes='Remaining TODO QA: remedial note; rollback'
        doc.save()
        incident=m6.raise_exception_from_rule(doc.name,'','Customs Hold','Critical','TODO QA','Critical remediation; rollback')
        self.assertTrue(m6.resolve_exception(incident['name'],'Reviewed source; rollback')['success'])

    def test_red_customs_contract_blocks_stage_without_new_critical_rule(self):
        from logistics_wizard.customs_engine import api as customs
        from logistics_wizard.costing_engine.operations import active_sheet
        doc=frappe.get_doc('Trade Case',os.environ.get('QA_ACTIVE_EXPORT_CASE','EXP-2026-0003'))
        sheet=active_sheet(doc.name)
        for row in sheet.cost_items:row.estimated_cost=row.actual_cost
        sheet.save()
        result=customs.create_customs_declaration(doc.name,trade_type='Export',currency='VND')
        declaration=frappe.get_doc('Customs Declaration',result['name'])
        declaration.customs_lane='Red';declaration.save()
        self.assertTrue(any('Luồng Đỏ' in r for r in m6.health(doc.name)['reasons']))
        doc.current_stage='Booking'
        with self.assertRaises(frappe.ValidationError):doc.save()

    def test_stage_unlocks_after_existing_critical_cost_is_corrected(self):
        doc=frappe.get_doc('Trade Case',os.environ.get('QA_ACTIVE_EXPORT_CASE','EXP-2026-0003'))
        from logistics_wizard.costing_engine.operations import active_sheet
        sheet=active_sheet(doc.name)
        for row in sheet.cost_items:
            row.estimated_cost=row.actual_cost
        sheet.save()
        self.assertNotEqual(m6.health(doc.name)['status'],'Critical')
        doc.current_stage='Booking';doc.save()
        self.assertEqual(doc.current_stage,'Booking')

    def test_new_action_requires_owner_and_due_date(self):
        for owner,due in [(None,None),(None,'2026-12-15')]:
            with self.subTest(owner=owner,due=due),self.assertRaises(frappe.ValidationError):
                m6.create_action_item(os.environ.get('QA_ACTIVE_IMPORT_CASE','IMP-2026-0007'),'TODO QA assignment',owner_user=owner,due_date=due)

    def test_assignment_requires_due_date_without_filling_fake_default(self):
        doc=frappe.get_doc('Trade Action Item',os.environ.get('QA_LEGACY_ACTION','TACT-2026-00005'))
        self.assertEqual(doc.status,'In Progress');self.assertFalse(doc.due_date)
        # Use the already configured owner, never invent a QA assignee.
        with self.assertRaises(frappe.ValidationError):
            m6.create_action_item(doc.trade_case,'TODO QA missing due',owner_user=doc.owner_user)
        with self.assertRaises(frappe.ValidationError):
            m6.update_action_item(doc.name,status='Completed',notes='QA result; rollback')

    def test_legacy_unmodified_assignment_can_save_notes(self):
        doc=frappe.get_doc('Trade Action Item',os.environ.get('QA_LEGACY_ACTION','TACT-2026-00005'))
        before=(doc.owner_user,doc.due_date,doc.status)
        doc.notes=(doc.notes or '')+' QA note; rollback';doc.save()
        self.assertEqual((doc.owner_user,doc.due_date,doc.status),before)

    def test_warehouse_1000_985_15_10_has_one_exception_after_reevaluation(self):
        from logistics_wizard.warehouse_engine import api as warehouse
        case=frappe.get_doc('Trade Case',os.environ.get('QA_ACTIVE_IMPORT_CASE','IMP-2026-0007'))
        names=frappe.get_all('Trade Warehouse Receipt',filters={'trade_case':case.name},pluck='name')
        self.assertFalse(names,'QA scenario must not overwrite an existing warehouse receipt')
        wh=frappe.get_all('Warehouse',filters={'company':case.company,'is_group':0},pluck='name',limit=1)[0]
        plan=warehouse.schedule_warehouse_receiving(case.name,wh,expected_qty=1000,shipment_tracking=case.shipment_tracking)
        counts=warehouse.record_warehouse_inspection(plan['name'],985,damaged_qty=10,container_seal_intact=1)
        self.assertEqual((counts['received_qty'],counts['missing_qty'],counts['damaged_qty']),(985,15,10))
        self.assertTrue(counts['discrepancy_alert'])
        filters={'trade_case':case.name,'rule_code':'RULE_08_WAREHOUSE_DISCREPANCY'}
        self.assertEqual(frappe.db.count('Shipment Exception',filters),1)
        m6.evaluate_case_exceptions(case.name,auto_create=True)
        m6.evaluate_case_exceptions(case.name,auto_create=True)
        self.assertEqual(frappe.db.count('Shipment Exception',filters),1)

    def test_closed_qa_cases_remain_verified(self):
        for cid,passed,na in [('IMP-2026-0008',8,0),('EXP-2026-0005',5,3)]:
            doc=frappe.get_doc('Trade Case',cid);result=stage_gate.evaluate(doc)
            self.assertEqual(doc.status,'Closed');self.assertEqual(result['passed_count'],passed)
            self.assertEqual(result['not_applicable_count'],na);self.assertTrue(result['can_close'])

if __name__=='__main__':
    os.chdir('/home/frappe/frappe-bench/sites')
    frappe.init('logistics.local');frappe.connect();frappe.set_user('Administrator')
    try:result=unittest.main(exit=False).result
    finally:frappe.db.rollback();frappe.destroy()
    raise SystemExit(not result.wasSuccessful())
