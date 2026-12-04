import unittest
from logistics_wizard import stage_gate


class FinanceGateTests(unittest.TestCase):
    def test_export_clearing_is_not_applicable(self):
        result=stage_gate.decisions({'name':'QA','trade_type':'Export'},{})
        gate=next(g for g in result['items'] if g['code']=='GATE_CLEARING')
        self.assertEqual(gate['status'],'NOT_APPLICABLE')

    def test_settlement_records_invoices_without_claiming_payment(self):
        result=stage_gate.settlement_items([{'invoice_number':'SIM-BILL','status':'Verified'}])
        self.assertEqual(result['status'],'PASS')
        self.assertNotIn('thanh toán',result['reason'].lower())

    def test_settlement_never_assumes_no_cost(self):
        self.assertEqual(stage_gate.settlement_items([])['status'],'UNVERIFIED')
        self.assertEqual(stage_gate.settlement_items([{'status':'Cancelled'}])['status'],'UNVERIFIED')
        for row in ({'invoice_number':'','status':'Verified'},{'invoice_number':'BILL','status':'Draft'}):
            self.assertEqual(stage_gate.settlement_items([row])['status'],'FAIL')
        self.assertEqual(stage_gate.settlement_items([{'invoice_number':'BILL','status':'Allocated'},{'status':'Cancelled'}])['status'],'PASS')

if __name__=='__main__':unittest.main()
