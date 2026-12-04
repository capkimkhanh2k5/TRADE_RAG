"""TODO scenarios as pure contracts, not proof of native records or browser layout."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'apps/logistics_wizard'))
from logistics_wizard import api as standalone_api
from logistics_wizard.exception_engine.rule_evaluator import compute_trade_case_health,evaluate_8_exception_rules
from logistics_wizard.doctype.trade_warehouse_receipt.trade_warehouse_receipt import TradeWarehouseReceipt

class TodoScenarioContracts(unittest.TestCase):
    def test_happy_path_health(self):
        sig={'trade_type':'Import','current_stage':'Cost Finalization','shipment':{'status':'Completed','delay_days':0},
             'documents':{'ready_count':10,'total_count':10,'percentage':100,'missing_urgent':[]},
             'customs':{'channel':'Green','clearance_status':'CLEARED'},
             'cost':{'variance_pct':-1.3,'invoices_total':1,'cost_finalization_status':'FINALIZED'},
             'warehouse':{'receiving_status':'COMPLETED','space_reserved':True,'discrepancy_alert':False}}
        self.assertEqual(compute_trade_case_health(sig,[])['status'],'Healthy')
        self.assertEqual(evaluate_8_exception_rules('TODO-HAPPY',sig),[])

    def test_delay_missing_co_attention_contract(self):
        sig={'trade_type':'Import','current_stage':'In Transit','shipment':{'status':'In Transit','delay_days':2},
             'documents':{'percentage':80,'missing_urgent':[{'code':'DOC-CO','name':'C/O Form E','type':'critical','deadline':'2026-10-05'}]},
             'customs':{'status':'Preparing','clearance_status':'NOT CLEARED'},'cost':{'variance_pct':7.9}}
        active=[{'status':'Open','severity':s} for s in ('High','Warning','Warning')]
        self.assertEqual(compute_trade_case_health(sig,active)['status'],'Attention')
        self.assertTrue({'RULE_01_ETA_DELAY','RULE_02_MISSING_DOCUMENT','RULE_04_COST_VARIANCE'}.issubset({r['rule_code'] for r in evaluate_8_exception_rules('TODO-DELAY',sig)}))

    def test_critical_export_red_contract(self):
        sig={'trade_type':'Export','current_stage':'Customs','customs':{'channel':'Red','clearance_status':'NOT CLEARED'}}
        self.assertEqual(compute_trade_case_health(sig,[{'status':'Open','severity':'Critical'}])['status'],'Critical')
        self.assertIn('RULE_03_CUSTOMS_OVERDUE',[r['rule_code'] for r in evaluate_8_exception_rules('TODO-EXPORT',sig)])

    def test_warehouse_1000_985_15_10_contract(self):
        doc=TradeWarehouseReceipt(dict(trade_case='TODO-WH',receiving_status='INSPECTING',expected_qty=1000,
                                      received_qty=985,damaged_qty=10,container_seal_intact=1))
        doc.validate()
        self.assertEqual(doc.missing_qty,15);self.assertEqual(doc.damaged_qty,10)
        self.assertEqual(doc.discrepancy_alert,1);self.assertIn('Missing: 15',doc.discrepancy_details)
        sig={'warehouse':dict(discrepancy_alert=True,damaged_qty=10,shipment_tracking='SHIP',receipt_name='WH')}
        hits=[r for r in evaluate_8_exception_rules('TODO-WH',sig) if r['rule_code']=='RULE_08_WAREHOUSE_DISCREPANCY']
        self.assertEqual(len(hits),1);self.assertEqual(hits[0]['shipment_tracking'],'SHIP')

if __name__=='__main__':unittest.main()
