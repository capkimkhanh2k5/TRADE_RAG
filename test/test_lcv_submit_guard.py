"""Small Submit regressions with transaction doubles; no site or ERP records."""
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from logistics_wizard.costing_engine import operations as ops


class Doc(dict):
    __getattr__ = dict.get


class SubmitGuardTests(unittest.TestCase):
    def run_submits(self, suppliers, refs):
        lock = threading.Lock()
        start = threading.Barrier(2)
        local = threading.local()
        results, locking_reads = [], []
        states = {'LCV-A': 0, 'LCV-B': 0}
        pi = Doc(name='PI-A', company='CO', supplier='SUP-A', bill_no='BILL-1')
        sheets = {name: Doc(name=name, company='CO', trade_case='CASE-' + name,
            trade_type='Import', status='Verified', docstatus=0, landed_cost_voucher=lcv,
            document_links=[Doc(is_active=1, document_type='Purchase Invoice', document_name='PI-A')],
            cost_items=[Doc(status='Verified', service_provider=supplier, invoice_number=ref)])
            for name, lcv, supplier, ref in zip(('SHEET-A', 'SHEET-B'), states, suppliers, refs)}

        def get_value(kind, name, fields, **kwargs):
            if kind == 'Company':
                self.assertTrue(kwargs.get('for_update'))
                if not lock.acquire(timeout=3):
                    raise AssertionError('Submit lock timed out')
                local.locked = True
                return 'CO'
            return states.get(name) if kind == 'Landed Cost Voucher' else pi if name == pi.name else None

        def sql(query, values, **kwargs):
            self.assertTrue(local.locked)
            locking_reads.append('FOR UPDATE' in query)
            # A non-locking read retains the request's pre-Submit snapshot.
            return [s for s in sheets.values() if s.name != values[1]
                and states[s.landed_cost_voucher] == 1] if 'FOR UPDATE' in query else []

        class Session:
            @property
            def user(self):
                return local.user

        fake = SimpleNamespace(db=SimpleNamespace(get_value=get_value, sql=sql),
            session=Session(), set_user=lambda user: setattr(local, 'user', user),
            get_all=lambda kind, filters, **kw: [s.name for s in sheets.values()
                if s.landed_cost_voucher == filters['landed_cost_voucher']],
            get_doc=lambda kind, name, **kw: sheets[name],
            throw=lambda message: (_ for _ in ()).throw(ValueError(message)))

        def submit(name):
            local.user, local.locked = 'Accounts User', False
            try:
                start.wait(timeout=3)
                ops.before_lcv_submit(Doc(name=name, company='CO'))
                states[name] = 1  # The caller commits while still holding the DB row lock.
                results.append('submitted')
            except ValueError:
                results.append('blocked')
            except BaseException as error:
                results.append(error)
            finally:
                if local.user != 'Accounts User':
                    results.append('actor leaked')
                if local.locked:
                    lock.release()

        with patch.object(ops, 'frappe', fake), patch.object(ops, 'receipt_links', return_value=[]):
            threads = [threading.Thread(target=submit, args=(name,)) for name in states]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(timeout=5)
            self.assertFalse(any(thread.is_alive() for thread in threads))
        self.assertEqual(locking_reads, [True, True])
        return sorted(results), states

    def test_two_drafts_same_pi_id_or_supplier_bill_only_one_submits(self):
        from logistics_wizard import hooks
        self.assertEqual(hooks.doc_events['Landed Cost Voucher']['before_submit'],
            'logistics_wizard.costing_engine.operations.before_lcv_submit')
        for refs in [('PI-A', 'BILL-1'), ('BILL-1', 'BILL-1')]:
            with self.subTest(refs=refs):
                results, states = self.run_submits(('SUP-A', 'SUP-A'), refs)
                self.assertEqual(results, ['blocked', 'submitted'])
                self.assertEqual(sum(states.values()), 1)

    def test_same_bill_number_from_different_suppliers_is_allowed(self):
        results, states = self.run_submits(('SUP-A', 'SUP-B'), ('BILL-1', 'BILL-1'))
        self.assertEqual(results, ['submitted', 'submitted'])
        self.assertEqual(sum(states.values()), 2)

    def test_pi_id_cannot_be_disguised_as_another_supplier_invoice(self):
        pi = Doc(name='PI-A', company='CO', supplier='SUP-A', bill_no='BILL-1')
        fake = SimpleNamespace(db=SimpleNamespace(get_value=lambda *a, **kw: pi),
            throw=lambda message: (_ for _ in ()).throw(ValueError(message)))
        with patch.object(ops, 'frappe', fake):
            for company, supplier in [('CO', 'SUP-B'), ('OTHER-CO', 'SUP-A')]:
                with self.subTest(company=company, supplier=supplier), self.assertRaises(ValueError):
                    ops._cost_invoice_keys(Doc(company=company, cost_items=[Doc(status='Verified',
                        service_provider=supplier, invoice_number='PI-A')]))

    def test_native_copy_without_source_sheet_link_cannot_bypass_guard(self):
        fake = SimpleNamespace(get_all=lambda *a, **kw: [],
            throw=lambda message: (_ for _ in ()).throw(ValueError(message)))
        with patch.object(ops, 'frappe', fake), self.assertRaises(ValueError):
            ops.before_lcv_submit(Doc(name='COPY', company='CO',
                taxes=[Doc(description='Trade Cost Sheet SHEET-A')]))


if __name__ == '__main__':
    unittest.main()
