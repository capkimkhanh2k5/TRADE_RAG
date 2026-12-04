"""Targeted responsibility service tests with an in-memory Frappe double; no native DB."""
import copy
import importlib.util
import sys
import types
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'apps/logistics_wizard'))
from logistics_wizard import api as standalone_api
from logistics_wizard.doctype.trade_warehouse_receipt.trade_warehouse_receipt import TradeWarehouseReceipt


class Denied(Exception):
    pass


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.records = {('Trade Case', 'CASE'): dict(doctype='Trade Case', name='CASE', status='Active',
            trade_type='Import', current_stage='Booking', shipments=[], shipment_tracking=None)}
        self.denied = set()
        self.events = []
        test = self

        class Doc(dict):
            __getattr__ = dict.get
            __setattr__ = dict.__setitem__

            def check_permission(self, action):
                if (self.doctype, action) in test.denied:
                    raise Denied(action)

            def as_dict(self):
                return copy.deepcopy(dict(self))

            def get_doc_before_save(self):
                old = test.records.get((self.doctype, self.name))
                return Doc(copy.deepcopy(old)) if old else None

            def is_new(self):
                return (self.doctype, self.name) not in test.records

            def insert(self):
                self.check_permission('create')
                self.name = self.name or 'DOC-' + str(len(test.records))
                if self.doctype == 'Shipment Exception':
                    self.setdefault('escalation_level', 0)
                    test.m6.validate_exception(self)
                else:
                    test.m6.validate_action(self)
                test.records[self.doctype, self.name] = self.as_dict()
                return self

            def save(self):
                self.check_permission('write')
                if self.doctype == 'Shipment Exception':
                    test.m6.validate_exception(self)
                else:
                    test.m6.validate_action(self)
                test.records[self.doctype, self.name] = self.as_dict()
                return self

        self.Doc = Doc

        def get_doc(doctype, name=None, **kwargs):
            if isinstance(doctype, dict):
                return Doc(copy.deepcopy(doctype))
            return Doc(copy.deepcopy(self.records[doctype, name]))

        def get_all(doctype, filters=None, pluck=None, **kwargs):
            self.events.append(('query', doctype))
            def matches(row):
                for key, wanted in (filters or {}).items():
                    actual = row.get(key)
                    if isinstance(wanted, list):
                        op, value = wanted
                        if op == 'is' and value == 'not set' and actual:
                            return False
                        if op == 'in' and actual not in value:
                            return False
                        if op == '!=' and actual == value:
                            return False
                    elif actual != wanted:
                        return False
                return True
            rows = [v for (dt, _), v in self.records.items() if dt == doctype and matches(v)]
            rows = rows[:kwargs.get('limit', len(rows))]
            return [r[pluck] for r in rows] if pluck else copy.deepcopy(rows)

        def throw(message, error=ValueError):
            raise error(message)

        def getdate(value=None):
            return date.fromisoformat(str(value)) if value else date(2026, 12, 3)

        def user_value(doctype, name, field):
            return {'warehouse@test': 'Warehouse user', 'insurance@test': 'Insurance user',
                    'replacement@test': 'Other user'}.get(name) if field == 'full_name' else name in (
                        'warehouse@test', 'insurance@test', 'replacement@test')

        def set_value(doctype, name, values, **kwargs):
            self.records[doctype, name].update(values)

        frappe = types.ModuleType('frappe')
        frappe.session = types.SimpleNamespace(user='tester@test')
        frappe.local = types.SimpleNamespace(site='mock', request=None)
        frappe.flags = types.SimpleNamespace(m6_batch=False)
        frappe.PermissionError = Denied
        frappe.get_doc, frappe.get_all, frappe.throw = get_doc, get_all, throw
        frappe.has_permission = lambda dt, action, *args: (dt, action) not in self.denied
        def sql(query, params):
            if 'tabTrade Action Item' not in query:
                self.events.append(('lock', 'Trade Case'))
                return []
            self.assertIn('for update', query)
            case_id, exception, title, exclude = params
            return [(name,) for name in get_all('Trade Action Item', filters={'trade_case': case_id,
                'shipment_exception': exception, 'action_title': title, 'name': ['!=', exclude]}, pluck='name', limit=1)]

        frappe.db = types.SimpleNamespace(get_value=user_value, set_value=set_value,
            sql=sql,
            exists=lambda dt, filters: bool(get_all(dt, filters=filters, pluck='name')))
        utils = types.ModuleType('frappe.utils')
        utils.cint = lambda v: int(v or 0)
        utils.getdate = getdate
        utils.get_datetime = lambda value: datetime.fromisoformat(str(value))
        utils.now_datetime = lambda: datetime(2026, 12, 3)
        path = Path(standalone_api.__file__).parent / 'exception_engine/operations.py'
        spec = importlib.util.spec_from_file_location('logistics_wizard.exception_engine.responsibility_test_operations', path)
        self.m6 = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {'frappe': frappe, 'frappe.utils': utils}):
            spec.loader.exec_module(self.m6)
        self.sig = dict(trade_type='Import', current_stage='Booking', customs={}, evidence_errors=[],
            cost={'cost_finalization_status': 'FINALIZED', 'invoices_total': 1},
            warehouse={'discrepancy_alert': True, 'received_qty': 985, 'damaged_qty': 10,
                       'discrepancy_details': 'Expected: 1000 / Received: 985 / Missing: 15 / Damaged: 10'})
        self.m6.collect = lambda *args: copy.deepcopy(self.sig)

    def warehouse_exception(self):
        return self.m6.raise_exception_from_rule('CASE', 'RULE_08_WAREHOUSE_DISCREPANCY',
            'Warehouse Discrepancy', 'Critical', 'Warehouse discrepancy', self.sig['warehouse']['discrepancy_details'],
            department='Warehouse', source_module='Warehouse')['name']

    def create(self, exception, index=0, **kwargs):
        values = dict(owner_user=['warehouse@test', 'insurance@test'][index], due_date='2026-12-15',
                      shipment_exception=exception)
        values.update(kwargs)
        return self.m6.create_action_item('CASE', self.m6.WAREHOUSE_ACTION_TITLES[index], **values)

    def test_counts_one_exception_two_recorded_responsibilities_no_automatic_actions(self):
        receipt = TradeWarehouseReceipt(dict(trade_case='CASE', receiving_status='INSPECTING', expected_qty=1000,
            received_qty=985, damaged_qty=10, container_seal_intact=1))
        receipt.validate()
        self.assertEqual((receipt.expected_qty, receipt.received_qty, receipt.missing_qty, receipt.damaged_qty), (1000, 985, 15, 10))
        self.m6.evaluate_case_exceptions('CASE')
        self.m6.evaluate_case_exceptions('CASE')
        docs = [d for (dt, _), d in self.records.items() if dt == 'Shipment Exception']
        self.assertEqual(len(docs), 1)
        self.assertEqual(docs[0]['description'].count('Trách nhiệm: Trưởng kho và Phụ trách bảo hiểm.'), 1)
        self.assertFalse(docs[0]['assigned_to'])
        self.assertFalse(any(dt == 'Trade Action Item' for dt, _ in self.records))
        roles = self.m6.get_case_exceptions_summary('CASE')['items'][0]['responsibilities']
        self.assertEqual([r['label'] for r in roles], ['Trưởng kho', 'Phụ trách bảo hiểm'])

    def test_two_independent_assignments_and_retries_preserve_existing_work_even_after_completion(self):
        exception = self.warehouse_exception()
        first = self.create(exception)
        second = self.create(exception, 1, due_date='2026-12-16')
        self.assertNotEqual(first['name'], second['name'])
        for result, owner, due in [(first, 'warehouse@test', '2026-12-15'), (second, 'insurance@test', '2026-12-16')]:
            doc = self.records['Trade Action Item', result['name']]
            self.assertEqual((doc['owner_user'], str(doc['due_date']), doc['department']), (owner, due, 'Warehouse'))
        self.m6.assign_exception(exception, 'warehouse@test', due_date='2026-12-14')
        self.m6.evaluate_case_exceptions('CASE')
        self.m6.evaluate_case_exceptions('CASE')
        assigned = self.records['Shipment Exception', exception]
        self.assertEqual((assigned['assigned_to'], str(assigned['due_date'])), ('warehouse@test', '2026-12-14'))
        self.assertEqual(sum(dt == 'Shipment Exception' for dt, _ in self.records), 1)
        self.assertEqual(sum(dt == 'Trade Action Item' for dt, _ in self.records), 2)
        self.records['Trade Action Item', first['name']]['status'] = 'Completed'
        before = copy.deepcopy(self.records)
        reused = self.create(exception, owner_user='replacement@test', due_date='2026-12-20')
        self.assertFalse(reused['created'])
        self.assertEqual(reused['name'], first['name'])
        self.assertEqual(self.records, before)
        self.assertEqual(self.events[-2:], [('lock', 'Trade Case'), ('query', 'Trade Action Item')])

    def test_required_enabled_user_and_explicit_due_date(self):
        exception = self.warehouse_exception()
        for values in [dict(owner_user=None), dict(owner_user='disabled@test'), dict(due_date=None), dict(due_date='bad-date')]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                self.create(exception, **values)
        self.assertFalse(any(dt == 'Trade Action Item' for dt, _ in self.records))

    def test_permissions_and_case_link_are_checked_before_create_or_reuse(self):
        exception = self.warehouse_exception()
        self.denied.add(('Trade Action Item', 'create'))
        with self.assertRaises(Denied): self.create(exception)
        self.denied.clear()
        self.create(exception)
        self.denied.add(('Trade Action Item', 'read'))
        with self.assertRaises(Denied): self.create(exception)
        self.denied.clear()
        self.records['Shipment Exception', exception]['trade_case'] = 'OTHER'
        with self.assertRaisesRegex(ValueError, 'không thuộc'): self.create(exception, 1)

    def test_controller_validation_rejects_duplicate_and_responsibility_rename(self):
        exception = self.warehouse_exception()
        first = self.create(exception)
        duplicate = self.Doc(doctype='Trade Action Item', trade_case='CASE', shipment_exception=exception,
            action_title=self.m6.WAREHOUSE_ACTION_TITLES[0], owner_user='replacement@test', due_date='2026-12-20', status='Open')
        with self.assertRaisesRegex(ValueError, 'đã tồn tại'): duplicate.insert()
        doc = self.m6.frappe.get_doc('Trade Action Item', first['name'])
        doc.action_title = 'Renamed'
        with self.assertRaisesRegex(ValueError, 'định danh'): doc.save()

    def test_red_critical_export_only_exposes_port_lead_action(self):
        self.m6.raise_exception_from_rule('CASE', 'RULE_03_CUSTOMS_OVERDUE', 'Customs Hold', 'Critical',
            'Physical inspection', 'Red channel', department='Customs', source_module='Customs')
        for trade_type, channel, clearance, expected in [('Export','Red','NOT CLEARED',True),
            ('Import','Red','NOT CLEARED',False), ('Export','Green','NOT CLEARED',False),
            ('Export','Red','CLEARED',False), ('Export',None,None,False)]:
            self.sig.update(trade_type=trade_type, customs={'channel': channel, 'clearance_status': clearance})
            with self.subTest(trade_type=trade_type, channel=channel, clearance=clearance):
                self.assertEqual(self.m6.get_case_exceptions_summary('CASE')['items'][0]['port_lead_assignment'], expected)
        self.sig.update(trade_type='Export', customs={'channel':'Red','clearance_status':'NOT CLEARED'})
        incident = next(v for (dt, _), v in self.records.items() if dt == 'Shipment Exception')
        incident['severity'] = 'High'
        self.assertFalse(self.m6.get_case_exceptions_summary('CASE')['items'][0]['port_lead_assignment'])


    def test_red_inspection_ranks_first_only_in_critical_export_context(self):
        self.m6.raise_exception_from_rule('CASE', 'RULE_04_COST_VARIANCE', 'Cost Variance', 'Critical',
            'Older critical cost', 'Cost evidence', due_date='2026-01-01')
        inspection = self.m6.raise_exception_from_rule('CASE', 'RULE_03_CUSTOMS_OVERDUE', 'Customs Hold',
            'Critical', 'Physical inspection', 'Red channel', due_date='2026-12-31')['name']
        for trade_type, channel, expected in [('Export', 'Red', inspection), ('Import', 'Red', None), ('Export', 'Green', None)]:
            self.sig.update(trade_type=trade_type, customs={'channel': channel, 'clearance_status': 'NOT CLEARED'})
            items = self.m6.get_case_exceptions_summary('CASE')['items']
            if expected:
                self.assertEqual(items[0]['id'], expected)
                self.assertTrue(items[0]['port_lead_assignment'])
            else:
                self.assertEqual(items[0]['exception_type'], 'Cost Variance')

    def test_live_close_api_raises_validation_with_all_reasons_without_saving(self):
        from unittest.mock import Mock
        from logistics_wizard import stage_gate
        doc = types.SimpleNamespace(name='CASE', status='Active', check_permission=Mock(), close_case=Mock(), save=Mock())
        result = stage_gate.decisions({'name':'CASE','trade_type':'Import'}, {'evidence_errors':['Runtime: unit missing evidence']})
        with patch.dict(sys.modules, {'logistics_wizard.exception_engine.operations': self.m6}), \
             patch.object(self.m6, 'case', return_value=doc) as get_case, \
             patch.object(stage_gate, 'live', return_value=True), patch.object(stage_gate, 'evaluate', return_value=result), \
             patch.object(self.m6.frappe, 'ValidationError', ValueError, create=True), \
             patch.object(standalone_api, 'frappe', self.m6.frappe):
            with self.assertRaises(ValueError) as blocked:
                standalone_api.close_trade_case('CASE')
            get_case.assert_called_once_with('CASE', lock=True)
        for reason in result['reasons']:
            self.assertIn(reason, str(blocked.exception))
        doc.check_permission.assert_called_once_with('write')
        doc.close_case.assert_not_called()
        doc.save.assert_not_called()
        self.assertEqual(doc.status, 'Active')

    def test_live_close_api_preserves_write_permission_check(self):
        from unittest.mock import Mock
        from logistics_wizard import stage_gate
        doc = types.SimpleNamespace(name='CASE', check_permission=Mock(side_effect=Denied()), close_case=Mock(), save=Mock())
        with patch.dict(sys.modules, {'logistics_wizard.exception_engine.operations': self.m6}), \
             patch.object(self.m6, 'case', return_value=doc), patch.object(stage_gate, 'live', return_value=True), \
             patch.object(stage_gate, 'evaluate') as evaluate:
            with self.assertRaises(Denied):
                standalone_api.close_trade_case('CASE')
            evaluate.assert_not_called()
        doc.save.assert_not_called()


if __name__ == '__main__':
    unittest.main()
