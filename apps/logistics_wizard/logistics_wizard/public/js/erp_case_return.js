/* B4 Navigation helper: keep active Trade Case when returning from ERPNext PR, LCV, TWHR, or Cost Sheet forms. */
(function (frappe) {
    'use strict';

    async function resolveCaseId(frm) {
        if (frm.doc && frm.doc.trade_case) {
            return frm.doc.trade_case;
        }
        try {
            if (frm.doctype === 'Purchase Receipt' && frm.doc.name && !frm.is_new()) {
                const r = await frappe.db.get_value('Trade Warehouse Receipt', { purchase_receipt: frm.doc.name }, 'trade_case');
                if (r && r.message && r.message.trade_case) return r.message.trade_case;
            } else if (frm.doctype === 'Landed Cost Voucher' && frm.doc.name && !frm.is_new()) {
                const r = await frappe.db.get_value('Trade Cost Sheet', { landed_cost_voucher: frm.doc.name }, 'trade_case');
                if (r && r.message && r.message.trade_case) return r.message.trade_case;
            }
        } catch (_) {}
        try {
            return (typeof sessionStorage !== 'undefined' && sessionStorage.getItem('lw_active_case_id')) || '';
        } catch (_) {
            return '';
        }
    }

    async function addReturnButtons(frm) {
        if (frm.is_new()) return;
        const caseId = await resolveCaseId(frm);
        if (!caseId) return;
        try {
            if (typeof sessionStorage !== 'undefined') sessionStorage.setItem('lw_active_case_id', caseId);
        } catch (_) {}
        const go = (page, tab) => {
            frappe.route_options = { case_id: caseId, tab };
            frappe.set_route(page);
        };
        frm.add_custom_button(__(`Quay lại Hồ sơ ${caseId}`), () => go('trade-case-overview', 'overview'), __('Điều hướng Case'));
        frm.add_custom_button(__(`Dashboard chi phí (${caseId})`), () => go('trade-cost-dashboard', 'cost'), __('Điều hướng Case'));
    }

    ['Purchase Receipt', 'Landed Cost Voucher', 'Trade Warehouse Receipt', 'Trade Cost Sheet'].forEach(doctype => {
        frappe.ui.form.on(doctype, {
            refresh(frm) {
                addReturnButtons(frm);
            }
        });
    });
})(frappe);
