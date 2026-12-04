"""Native regression on existing QA Cases; run through bench Python stdin.

Set QA_IMPORT_CASE/QA_EXPORT_CASE for an equivalent prepared QA dataset.
All temporary sheets and derived cache writes rollback; no fixtures are seeded.
"""
import os, unittest
import frappe
from logistics_wizard import stage_gate, api
from logistics_wizard.costing_engine import api as costing
from logistics_wizard.exception_engine.operations import collect, health


class FinalFindingsNative(unittest.TestCase):
    def setUp(self):
        self.case=frappe.get_doc('Trade Case',os.environ.get('QA_IMPORT_CASE','IMP-2026-0008'))
        self.original=stage_gate.evaluate(self.case)
        self.assertTrue(self.original['can_close'])

    def tearDown(self):
        frappe.db.rollback()
        self.assertTrue(stage_gate.evaluate(self.case.name)['can_close'])

    def new_sheet(self,status):
        return frappe.get_doc(dict(doctype='Trade Cost Sheet',trade_case=self.case.name,
            company=self.case.company,trade_type='Import',currency='VND',conversion_rate=1,
            allocation_rule='By Value',status=status,remarks='Final QA regression; ROLLBACK')).insert()

    def test_newer_cancelled_sheet_cannot_hide_active_evidence(self):
        summary=costing.get_case_cost_summary(self.case.name)
        dashboard=costing.get_cost_dashboard_data(self.case.name)
        signal=collect(self.case.name);before_health=health(self.case.name)
        cancelled=self.new_sheet('Cancelled')
        self.assertEqual(costing.get_case_cost_summary(self.case.name),summary)
        self.assertEqual(costing.get_cost_dashboard_data(self.case.name)['cost_sheet_name'],dashboard['cost_sheet_name'])
        self.assertEqual(collect(self.case.name)['cost'],signal['cost'])
        self.assertEqual(health(self.case.name),before_health)
        self.assertEqual(stage_gate.evaluate(self.case)['items'],self.original['items'])
        related=api.get_trade_case_overview_data(self.case.name)['related_erp_documents']
        self.assertNotIn(cancelled.name,[r['name'] for r in related])

    def test_multiple_active_sheets_remain_unverified(self):
        self.new_sheet('Draft')
        gates={g['code']:g['status'] for g in stage_gate.evaluate(self.case)['items']}
        for code in ('GATE_LCV','GATE_CLEARING','GATE_SETTLEMENT'):
            self.assertEqual(gates[code],'UNVERIFIED')
        self.assertEqual(costing.get_case_cost_summary(self.case.name)['cost_finalization_status'],'UNVERIFIED')
        self.assertTrue(collect(self.case.name)['evidence_errors'])
        with self.assertRaises(frappe.ValidationError):costing.get_cost_dashboard_data(self.case.name)
        self.assertFalse(api.get_trade_case_overview_data(self.case.name)['quick_actions']['can_close'])

    def test_only_cancelled_sheet_cannot_supply_summary_or_gate(self):
        name=costing.get_cost_dashboard_data(self.case.name)['cost_sheet_name']
        sheet=frappe.get_doc('Trade Cost Sheet',name);sheet.status='Cancelled';sheet.save()
        self.assertEqual(costing.get_case_cost_summary(self.case.name)['cost_finalization_status'],'UNVERIFIED')
        self.assertIsNone(costing.get_cost_dashboard_data(self.case.name)['cost_sheet_name'])
        self.assertFalse(stage_gate.evaluate(self.case)['can_close'])

    def test_closed_cases_and_label(self):
        for name,passed,na in ((self.case.name,8,0),(os.environ.get('QA_EXPORT_CASE','EXP-2026-0005'),5,3)):
            doc=frappe.get_doc('Trade Case',name);result=stage_gate.evaluate(doc)
            self.assertEqual(doc.status,'Closed');self.assertTrue(result['can_close'])
            self.assertEqual(result['passed_count'],passed);self.assertEqual(result['not_applicable_count'],na)
            self.assertEqual(next(g['label'] for g in result['items'] if g['code']=='GATE_EXCEPTIONS'),'7. Không còn ngoại lệ đang hoạt động')


if __name__=='__main__':
    os.chdir('/home/frappe/frappe-bench/sites')
    frappe.init('logistics.local');frappe.connect();frappe.set_user('Administrator')
    try:
        result=unittest.main(exit=False).result
    finally:frappe.db.rollback();frappe.destroy()
    raise SystemExit(not result.wasSuccessful())
