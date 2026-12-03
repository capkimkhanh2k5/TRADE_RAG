import unittest
from copy import deepcopy
from logistics_wizard.doctype.trade_case.trade_case import TradeCase
from logistics_wizard.stage_gate import decisions,PASS,FAIL,UNKNOWN,NA


class GateIntegration(unittest.TestCase):
    def setUp(self):
        self.doc={'name':'QA','trade_type':'Import'}
        self.sig={'shipments':[{'shipment_id':'A','status':'Completed','ata':'2026-12-01','delay_days':0}],
            'documents':{'percentage':100,'total_count':6,'ready_count':6,'missing_urgent':[]},
            'customs_by_shipment':{'A':{'clearance_status':'CLEARED'}},'customs':{'clearance_status':'CLEARED'},
            'warehouse':{'receipts':[{'receiving_status':'COMPLETED','inspection_completed':True,'stock_receipt_effective':True,'purchase_receipt_docstatus':1}]},
            'cost':{'receipt_coverage_verified':True,'lcv_docstatus':1,'stock_cost_effective':True,'cost_finalization_status':'FINALIZED'},
            'active_exceptions':[],'evidence_errors':[]}

    def gates(self):return {g['code']:g for g in decisions(self.doc,self.sig)['items']}

    def test_caches_and_caller_overrides_cannot_authorize_close(self):
        doc=TradeCase(dict(name='QA',trade_type='Import',current_stage='Closed',document_readiness_pct=100,
            customs_cleared=1,costs_finalized=1,open_exceptions_count=0,critical_exceptions_count=0))
        ok,checks=doc.can_close({c:True for c,_ in doc.STAGE_GATE_DEFINITIONS})
        self.assertFalse(ok)

    def test_operational_evidence_does_not_approve_unknown_financial_policy(self):
        r=decisions(self.doc,self.sig)
        self.assertEqual(r['total_count'],8);self.assertEqual(r['passed_count'],6)
        self.assertFalse(r['can_close']);self.assertEqual(self.gates()['GATE_CLEARING']['status'],UNKNOWN)
        self.assertEqual(self.gates()['GATE_SETTLEMENT']['status'],UNKNOWN)

    def test_export_does_not_require_import_receiving_or_lcv(self):
        self.doc['trade_type']='Export';self.sig['warehouse']={};self.sig['cost']={}
        for code in ('GATE_WAREHOUSE','GATE_LCV'):
            self.assertEqual(self.gates()[code]['status'],NA);self.assertFalse(self.gates()[code]['passed'])

    def test_all_shipments_and_ata_are_checked(self):
        self.sig['shipments'].append({'shipment_id':'B','status':'In Transit'})
        self.assertEqual(self.gates()['GATE_SHIPMENT']['status'],FAIL)
        self.sig['shipments'][1]['status']='Completed'
        self.assertEqual(self.gates()['GATE_SHIPMENT']['status'],UNKNOWN)
        self.assertEqual(self.gates()['GATE_CUSTOMS']['status'],UNKNOWN)

    def test_pr_and_lcv_draft_cancelled_cannot_pass(self):
        for status in (0,2):
            self.sig['warehouse']['receipts'][0]['purchase_receipt_docstatus']=status
            self.sig['cost']['lcv_docstatus']=status
            self.assertEqual(self.gates()['GATE_WAREHOUSE']['status'],FAIL)
            self.assertEqual(self.gates()['GATE_LCV']['status'],FAIL)

    def test_discrepancy_and_inactive_risk_are_blocking(self):
        self.sig['warehouse']['receipts'][0]['discrepancy_alert']=True
        self.assertEqual(self.gates()['GATE_WAREHOUSE']['status'],FAIL)
        self.sig['shipments'][0]['delay_days']=5
        self.assertEqual(self.gates()['GATE_EXCEPTIONS']['status'],FAIL)
        self.sig['shipments'][0]['delay_days']=0
        self.sig['active_exceptions']=[{'name':'WARNING','severity':'Warning'}]
        self.assertEqual(self.gates()['GATE_EXCEPTIONS']['status'],FAIL)

    def test_missing_and_query_failure_never_pass(self):
        self.sig['documents']['total_count']=0
        self.assertEqual(self.gates()['GATE_DOCS']['status'],UNKNOWN)
        self.sig['evidence_errors']=['customs: query failure','cost: query failure']
        for code in ('GATE_CUSTOMS','GATE_LCV','GATE_EXCEPTIONS'):
            self.assertEqual(self.gates()[code]['status'],UNKNOWN)

if __name__=='__main__':unittest.main()
