import unittest
from unittest.mock import patch
from logistics_wizard.exception_engine import rule_evaluator as rules


class M6Rules(unittest.TestCase):
    def test_health_uses_canonical_and_legacy_config(self):
        for config in ({'eta_warning_days':5,'eta_critical_days':9,'cost_variance_warning_pct':20,'cost_variance_critical_pct':30},
                       {'delay_warning_days':5,'delay_critical_days':9,'cost_variance_warn_pct':20,'cost_variance_critical_pct':30}):
            with patch.object(rules,'get_trade_thresholds',return_value=config):
                self.assertEqual(rules.compute_trade_case_health({'shipment':{'delay_days':3},'cost':{'variance_pct':15}})['status'],'Healthy')

    def test_secondary_shipment_is_not_hidden_by_primary(self):
        sig={'shipments':[{'shipment_id':'PRIMARY','delay_days':0},{'shipment_id':'SECOND','delay_days':5}],
             'shipment':{'shipment_id':'PRIMARY','delay_days':0}}
        hits=rules.evaluate_8_exception_rules('CASE',sig)
        self.assertEqual([h['shipment_tracking'] for h in hits if h['rule_code']=='RULE_01_ETA_DELAY'],['SECOND'])
        self.assertEqual(rules.compute_trade_case_health(sig)['status'],'Critical')

    def test_export_has_no_import_warehouse_or_lcv_alert(self):
        sig={'trade_type':'Export','shipment':{'status':'Completed'},
             'warehouse':{'discrepancy_alert':True,'damaged_qty':5},
             'cost':{'invoices_total':1,'cost_finalization_status':'ALMOST READY'}}
        hits=rules.evaluate_8_exception_rules('CASE',sig)
        self.assertFalse(any(h['rule_code'].startswith(('RULE_07','RULE_08')) for h in hits))

    def test_missing_evidence_is_attention_and_resolved_does_not_count(self):
        self.assertEqual(rules.compute_trade_case_health({'evidence_errors':['warehouse unavailable']})['status'],'Attention')
        self.assertEqual(rules.compute_trade_case_health({},[{'status':'Closed','severity':'Critical'}])['status'],'Healthy')

    def test_import_received_requires_real_finalization(self):
        sig={'trade_type':'Import','warehouse':{'inspection_completed':True,'stock_receipt_effective':True,'receiving_status':'COMPLETED'},
             'cost':{'invoices_total':1,'cost_finalization_status':'ALMOST READY','stock_cost_effective':False}}
        self.assertIn('RULE_07_COST_NOT_FINALIZED',[h['rule_code'] for h in rules.evaluate_8_exception_rules('CASE',sig)])
        sig['cost'].update(cost_finalization_status='FINALIZED',stock_cost_effective=True)
        self.assertNotIn('RULE_07_COST_NOT_FINALIZED',[h['rule_code'] for h in rules.evaluate_8_exception_rules('CASE',sig)])

    def test_customs_hold_on_secondary_and_actual_stale_hours_use_current_config(self):
        sig={'shipments':[{'shipment_id':'A','status':'In Transit','is_stale':True,'stale_hours':50},{'shipment_id':'B','status':'In Transit'}],
             'customs_by_shipment':{'A':{'clearance_status':'CLEARED'},'B':{'channel':'Red','clearance_status':'NOT CLEARED'}}}
        hits=rules.evaluate_8_exception_rules('CASE',sig,thresholds={'stale_threshold_hours':100})
        self.assertNotIn('RULE_05_STALE_TRACKING',[h['rule_code'] for h in hits])
        self.assertEqual([h['shipment_tracking'] for h in hits if h['rule_code']=='RULE_03_CUSTOMS_OVERDUE'],['B'])

    def test_demurrage_uses_actual_arrival_and_installed_customs_status(self):
        sig={'shipment':{'status':'Customs Clearance','current_eta':'2026-11-01'}}
        self.assertNotIn('RULE_06_DEMURRAGE_RISK',[h['rule_code'] for h in rules.evaluate_8_exception_rules('CASE',sig,'2026-12-03')])
        sig['shipment']['ata']='2026-11-25'
        self.assertIn('RULE_06_DEMURRAGE_RISK',[h['rule_code'] for h in rules.evaluate_8_exception_rules('CASE',sig,'2026-12-03')])

    def test_action_radar_routes_directly_to_issue_resolution(self):
        from logistics_wizard import api

        def fake_lookup(doctype, case_id):
            if doctype == 'Customs Declaration' and case_id == 'IMP-1':
                return ['CDEC-001']
            if doctype == 'Trade Warehouse Receipt' and case_id == 'IMP-2':
                return ['WHR-001', 'WHR-002']
            return []

        cost_res = api._resolve_action_alert_target(
            {'name': 'EXC-1', 'trade_case': 'IMP-1', 'exception_type': 'Cost Variance'},
            doc_lookup=fake_lookup,
        )
        self.assertEqual(cost_res['target_route'], ['trade-cost-dashboard'])
        self.assertEqual(cost_res['target_options'], {'case_id': 'IMP-1', 'tab': 'cost'})

        customs_res = api._resolve_action_alert_target(
            {'name': 'EXC-2', 'trade_case': 'IMP-1', 'exception_type': 'Customs Hold'},
            doc_lookup=fake_lookup,
        )
        self.assertEqual(customs_res['target_route'], ['Form', 'Customs Declaration', 'CDEC-001'])

        wh_multi = api._resolve_action_alert_target(
            {'name': 'EXC-3', 'trade_case': 'IMP-2', 'exception_type': 'Warehouse Discrepancy'},
            doc_lookup=fake_lookup,
        )
        self.assertEqual(wh_multi['target_route'], ['List', 'Trade Warehouse Receipt', {'trade_case': 'IMP-2'}])

        doc_res = api._resolve_action_alert_target(
            {'name': 'EXC-4', 'trade_case': 'IMP-1', 'exception_type': 'Missing Document'},
            doc_lookup=fake_lookup,
        )
        self.assertEqual(doc_res['target_route'], ['List', 'Trade Document', {'trade_case': 'IMP-1'}])

        trk_res = api._resolve_action_alert_target(
            {'name': 'EXC-5', 'trade_case': 'IMP-1', 'shipment_tracking': 'SHP-1', 'exception_type': 'Demurrage/Detention Risk'},
            doc_lookup=fake_lookup,
        )
        self.assertEqual(trk_res['target_route'], ['shipment-tracking-hub'])
        self.assertEqual(trk_res['target_options'], {'shipment': 'SHP-1', 'tab': 'tracking'})

        exc_res = api._resolve_action_alert_target(
            {'name': 'EXC-6', 'trade_case': '', 'exception_type': 'Unknown Type'},
            doc_lookup=fake_lookup,
        )
        self.assertEqual(exc_res['target_route'], ['Form', 'Shipment Exception', 'EXC-6'])

if __name__=='__main__':unittest.main()
