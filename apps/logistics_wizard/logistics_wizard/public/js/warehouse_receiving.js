/* M5 Desk presentation. Counts, permissions and verification come from the server. */
(function (root, frappe) {
    'use strict';
    const API = 'logistics_wizard.warehouse_engine.api.';
    const PR = 'logistics_wizard.warehouse_engine.purchase_receipt.';
    const GROUP = 'Kho & Purchase Receipt';
    const LABELS = ['Kiểm đếm hàng', 'Tạo / tìm PR Draft', 'Liên kết PR có sẵn', 'Mở Purchase Receipt', 'Đồng bộ từ PR', 'Làm mới xác minh'];
    const REUSE_LABEL = 'Kiểm tra / dùng lại PR đang liên kết';
    const STATES = {
        NOT_LINKED: 'Chưa liên kết PR', DRAFT: 'PR Draft — chưa có hiệu lực',
        VERIFIED_SUBMITTED: 'PR Submitted — đã xác minh', CANCELLED: 'PR đã Cancelled — không còn hiệu lực',
        UNVERIFIED: 'Chưa xác minh được PR'
    };
    const esc = value => frappe.utils.escape_html(String(value == null ? '' : value));
    const qty = value => value == null ? 'Chưa kiểm đếm' : esc(value);
    const link = (doctype, name) => name ? `<a href="#" data-m5-doctype="${esc(doctype)}" data-m5-name="${esc(name)}">${esc(name)}</a>` : '—';
    const fail = message => { throw new Error(message); };

    function request(method, args, write = false) {
        return new Promise((resolve, reject) => {
            let settled = false;
            let xhr;
            const finish = (fn, value) => {
                if (settled) return;
                settled = true;
                clearTimeout(timer);
                fn(value);
            };
            // frappe.call v16 does not forward a timeout option to ajax.
            const timer = setTimeout(() => {
                finish(reject, new Error(write ? 'Hết thời gian chờ. Chưa biết kết quả ghi; hãy làm mới xác minh trước khi thử lại.' : 'Hết thời gian chờ đọc trạng thái kho.'));
                if (xhr && xhr.abort) xhr.abort();
            }, 30000);
            try {
                xhr = frappe.call({
                    method, args, type: write ? 'POST' : 'GET', freeze: write,
                    freeze_message: 'Đang xử lý kho / Purchase Receipt…',
                    callback(r) {
                        const data = r && !r.exc && r.message;
                        if (!data || typeof data !== 'object' || Array.isArray(data)) {
                            finish(reject, new Error('Phản hồi máy chủ không hợp lệ. Hãy làm mới xác minh.'));
                        } else if (data.success === false && !data.selection_required) {
                            finish(reject, new Error(data.error || 'Máy chủ từ chối thao tác.'));
                        } else finish(resolve, data);
                    },
                    error(response) {
                        // v16's 417 handler passes parsed JSON, not the jqXHR.
                        const payload = response && (response.responseJSON || response) || {};
                        const httpStatus = response && response.status || xhr && xhr.status;
                        const detail = String(payload.exception || '');
                        const validation = httpStatus === 417 && payload.exc_type === 'ValidationError' &&
                            !/concurrent|refresh verification|timestamp|deadlock|permission|session|login|not permitted/i.test(detail);
                        const error = new Error(validation ? detail.replace(/^.*ValidationError:\s*/, '') :
                            'Không thực hiện được yêu cầu. Kiểm tra quyền / kết nối rồi làm mới xác minh; nếu là đồng bộ, có thể kiểm đếm thủ công.');
                        error.validationRefusal = validation;
                        finish(reject, error);
                    }
                });
            } catch (error) { finish(reject, error); }
        });
    }

    function validateSummary(data, caseId, receiptName) {
        if (typeof data.has_receipt !== 'boolean' || data.case_id !== caseId ||
            (receiptName && data.receipt_name !== receiptName) ||
            (data.has_receipt && (!data.receipt_name || !Object.hasOwn(STATES, data.purchase_receipt_verification))) ||
            (data.stock_receipt_effective === true && (data.purchase_receipt_verification !== 'VERIFIED_SUBMITTED' || data.purchase_receipt_docstatus !== 1)) ||
            (data.purchase_receipt_verification === 'VERIFIED_SUBMITTED' && (data.stock_receipt_effective !== true || data.purchase_receipt_docstatus !== 1))) {
            fail('Không xác minh được phản hồi kho cho hồ sơ / phiếu hiện tại.');
        }
        return data;
    }

    function renderSummary(s, latest = false) {
        const scope = latest ? '<p class="text-muted">Phiếu kho mới nhất của Case; không phải tổng mọi đợt nhận và không chứng minh từng PO Item đã nhận đủ.</p>' : '';
        if (!s.has_receipt) return scope + '<p>Chưa có phiếu tiếp nhận kho. Mở danh sách Trade Warehouse Receipt từ Workspace để lập phiếu.</p>';
        const row = (key, value) => `<tr><td class="tc-kv-key">${key}</td><td class="tc-kv-val">${value}</td></tr>`;
        const warning = s.inspection_completed && !s.stock_receipt_effective
            ? '<div class="tc-urgent-doc-alert">Đã hoàn tất thao tác kiểm đếm nhưng PR chưa được xác minh có hiệu lực nhập kho.</div>' : '';
        const discrepancy = s.discrepancy_alert
            ? `<div class="tc-urgent-doc-alert">Bất thường: ${esc(s.discrepancy_details || 'Xem kết quả kiểm đếm trên phiếu kho.')}</div>` : '';
        const prLink = s.permissions && s.permissions.read_pr ? link('Purchase Receipt', s.purchase_receipt) : '—';
        return scope + warning + discrepancy + `<table class="tc-kv-table table table-bordered">
            ${row('Kiểm đếm', esc(s.receiving_status) + (s.inspection_completed ? ' — hoàn tất thao tác' : ' — chưa hoàn tất thao tác'))}
            ${row('Dự kiến / đã kiểm đếm', qty(s.expected_qty) + ' / ' + qty(s.received_qty))}
            ${row('Thiếu / thừa / hỏng', s.received_qty == null ? 'Chưa kiểm đếm' : qty(s.missing_qty) + ' / ' + qty(s.excess_qty) + ' / ' + qty(s.damaged_qty))}
            ${row('Hàng đạt (tính toán, chưa phê duyệt) / Seal', qty(s.accepted_qty) + ' / ' + (s.container_seal_intact === true ? 'Còn nguyên vẹn' : s.container_seal_intact === false ? 'Seal bất thường' : 'Chưa xác định'))}
            ${row('Purchase Receipt', prLink + ' — ' + esc(STATES[s.purchase_receipt_verification] || STATES.UNVERIFIED))}
            ${row('Nhập kho có hiệu lực', s.stock_receipt_effective === true ? 'PR Submitted hợp lệ đã được xác minh' : 'Chưa có bằng chứng PR hợp lệ đang có hiệu lực')}
        </table><details class="m5-receiving-details"><summary>Chi tiết kế hoạch và bằng chứng</summary><table class="tc-kv-table table table-bordered">
            ${row('Phiếu kho', link('Trade Warehouse Receipt', s.receipt_name))}
            ${row('Trade Case / PO', link('Trade Case', s.case_id) + ' / ' + link('Purchase Order', s.purchase_order))}
            ${row('Shipment Tracking', link('Shipment Tracking', s.shipment_tracking))}
            ${row('Kho / đội tiếp nhận', esc(s.warehouse || '—') + ' / ' + esc(s.receiving_team || '—'))}
            ${row('Mặt bằng kho', s.space_reserved === true ? 'Đã bố trí' : (s.space_reserved === false ? 'Chưa bố trí' : 'Chưa xác định'))}
            ${row('Ngày dự kiến / thực tế', esc(s.expected_arrival || '—') + ' / ' + esc(s.actual_arrival || '—'))}
            ${row('Người / thời điểm kiểm đếm', esc(s.inspected_by || '—') + ' / ' + esc(s.inspected_at || '—'))}
            ${row('PR docstatus', s.purchase_receipt_docstatus == null ? 'Chưa xác minh' : esc(s.purchase_receipt_docstatus))}
        </table></details>`;
    }

    function bindLinks(panel) {
        panel.off('click.m5Warehouse').on('click.m5Warehouse', '[data-m5-doctype]', function (event) {
            event.preventDefault();
            frappe.set_route('Form', this.getAttribute('data-m5-doctype'), this.getAttribute('data-m5-name'));
        });
    }

    function state(frm) {
        return frm._m5Warehouse || (frm._m5Warehouse = { busy: false, ticket: 0, buttons: [] });
    }

    function errorMessage(error) {
        frappe.msgprint({title: 'Không hoàn tất thao tác kho', indicator: 'red', message: esc(error.message || 'Không đọc được kết quả; hãy làm mới xác minh.')});
    }

    function saved(frm) {
        if (frm.is_new() || frm.is_dirty()) fail('Hãy lưu phiếu hợp lệ bằng nút Save trước khi thực hiện thao tác kho / PR.');
    }

    function addButton(frm, index, callback, label = LABELS[index]) {
        const button = frm.add_custom_button(label, callback, GROUP);
        // Frappe v16 returns undefined if this grouped item already exists
        // (e.g. overlapping native/form refresh). The action remains registered.
        if (button && typeof button.prop === 'function') {
            state(frm).buttons.push(button);
            button.prop('disabled', state(frm).busy);
        }
    }

    async function mutate(frm, method, args, dialog) {
        const st = state(frm);
        if (st.busy) return;
        try {
            saved(frm);
            if (!st.summary) fail('Hãy làm mới xác minh trước khi thử thao tác ghi tiếp theo.');
        } catch (error) { errorMessage(error); return; }
        st.busy = true;
        let confirmed = false;
        try {
            st.buttons.forEach(b => b.prop('disabled', true));
            if (dialog) dialog.get_primary_btn().prop('disabled', true);
            const result = await request(method, args, true);
            if (result.selection_required) {
                if (result.success !== false) fail('Phản hồi lựa chọn PR không hợp lệ.');
                if (!Array.isArray(result.candidates) || !result.candidates.length || result.candidates.some(n => typeof n !== 'string' || !n)) fail('Danh sách lựa chọn PR không hợp lệ.');
                linkDialog(frm, result.candidates);
                return;
            }
            if (result.success !== true || (method.startsWith(PR) && method !== PR + 'sync_warehouse_inspection_from_purchase_receipt' && (typeof result.purchase_receipt !== 'string' || !result.purchase_receipt.trim()))) fail('Máy chủ chưa xác nhận chứng từ / thao tác thành công.');
            confirmed = true;
            st.summary = null;
            if (dialog) dialog.hide();
            await frm.reload_doc();
            const fresh = await refresh(frm);
            if (!fresh) fail('Máy chủ đã xác nhận thao tác; chưa đọc lại được phiếu. Hãy làm mới xác minh.');
            const message = result.purchase_receipt
                ? (result.reused ? 'Đang sử dụng PR hiện hữu: ' : (method === PR + 'create_purchase_receipt_draft' ? 'Đã tạo PR Draft: ' : 'Đã liên kết PR: ')) + result.purchase_receipt
                : 'Máy chủ đã xác nhận kết quả kiểm đếm. Xem chi tiết và discrepancy trên phiếu.';
            frappe.show_alert({message: esc(message), indicator: 'green'});
        } catch (error) {
            if (!confirmed && error.validationRefusal && method === API + 'record_warehouse_inspection') {
                // Backend rejected the whole request. Re-read state/permissions
                // before permitting correction in the same dialog.
                const fresh = await refresh(frm);
                if (fresh && fresh.permissions && fresh.permissions.write) {
                    errorMessage(error);
                    return;
                }
            }
            st.summary = null;
            if (st.panel) st.panel.html('<p class="text-warning">Cần làm mới xác minh trước thao tác tiếp theo; không suy ra kết quả từ trạng thái cũ.</p>');
            LABELS.slice(0, 5).concat(REUSE_LABEL).forEach(label => frm.remove_custom_button(label, GROUP));
            errorMessage(confirmed ? new Error('Máy chủ đã xác nhận thao tác nhưng chưa đọc lại được phiếu. Hãy làm mới xác minh.') : error);
        } finally {
            st.busy = false;
            st.buttons.forEach(b => b.prop('disabled', false));
            if (dialog) dialog.get_primary_btn().prop('disabled', false);
        }
    }

    function showDialog(dialog) {
        // Reserve room beside the fixed Desk FAB without changing that widget.
        // Scope this to our three dialogs; allow labels to wrap on narrow screens.
        if (dialog.$wrapper) {
            dialog.$wrapper.find('.modal-footer').css('padding-right', '5rem');
            dialog.get_primary_btn().css({'max-width': '100%', 'white-space': 'normal'});
        }
        dialog.show();
        return dialog;
    }

    function linkDialog(frm, candidates) {
        const dialog = new frappe.ui.Dialog({
            title: 'Chọn PR để backend xác minh và liên kết',
            fields: [{fieldname: 'purchase_receipt', fieldtype: candidates ? 'Select' : 'Link',
                label: 'Purchase Receipt', options: candidates ? [''].concat(candidates) : 'Purchase Receipt',
                default: '', reqd: 1}],
            primary_action_label: 'Xác minh và liên kết',
            primary_action(values) {
                if (!values.purchase_receipt || (candidates && !candidates.includes(values.purchase_receipt))) { errorMessage(new Error('Hãy chủ động chọn PR; không tự chọn dòng đầu.')); return; }
                return mutate(frm, PR + 'link_purchase_receipt', {receipt_name: frm.doc.name, purchase_receipt: values.purchase_receipt}, dialog);
            }
        });
        return showDialog(dialog);
    }

    function inspectionDialog(frm) {
        const s = state(frm).summary;
        const dialog = new frappe.ui.Dialog({
            title: 'Ghi kết quả kiểm đếm thực tế',
            fields: [
                {fieldname: 'received_qty', fieldtype: 'Float', label: 'Tổng thực nhận (gồm hàng hỏng)', default: s.received_qty == null ? undefined : s.received_qty, reqd: 1},
                {fieldname: 'damaged_qty', fieldtype: 'Float', label: 'Hàng hư hỏng đã xác định', default: s.damaged_qty},
                {fieldname: 'container_seal_intact', fieldtype: 'Check', label: 'Seal còn nguyên vẹn', default: s.container_seal_intact ? 1 : 0},
                {fieldname: 'actual_arrival', fieldtype: 'Date', label: 'Ngày thực tế về kho', default: s.actual_arrival},
                {fieldname: 'remarks', fieldtype: 'Small Text', label: 'Ghi chú', default: frm.doc.remarks},
                {fieldname: 'count_confirmed', fieldtype: 'Check', label: 'Tôi đã kiểm đếm thực tế, kể cả khi thực nhận bằng 0', default: 0},
                {fieldname: 'finalize_if_clean', fieldtype: 'Check', label: 'Hoàn tất kiểm đếm nếu kết quả hợp lệ (chưa ghi sổ kho)', default: 0}
            ],
            primary_action_label: 'Lưu kết quả kiểm đếm',
            primary_action(values) {
                if (!values.count_confirmed) { errorMessage(new Error('Cần xác nhận đã kiểm đếm; để trống không có nghĩa thực nhận bằng 0.')); return; }
                const args = {receipt_name: frm.doc.name};
                ['received_qty', 'damaged_qty', 'container_seal_intact', 'actual_arrival', 'remarks', 'finalize_if_clean'].forEach(key => { args[key] = values[key]; });
                return mutate(frm, API + 'record_warehouse_inspection', args, dialog);
            }
        });
        return showDialog(dialog);
    }

    function syncDialog(frm) {
        const dialog = new frappe.ui.Dialog({
            title: 'Đồng bộ kiểm đếm từ một PR Submitted',
            fields: [
                {fieldtype: 'HTML', options: '<p>Chọn Stock UOM của các số tổng hiện có trên phiếu kho. Chỉ đồng bộ một PR, mọi dòng phải cùng Stock UOM. Mixed UOM, rejected quantity hoặc damaged đã ghi nhận cần kiểm đếm thủ công. Không tự coi rejected là damaged; không chứng minh từng PO Item đã nhận đủ.</p>'},
                {fieldname: 'quantity_uom', fieldtype: 'Link', options: 'UOM', label: 'Xác nhận UOM của các số tổng phiếu kho', reqd: 1}
            ],
            primary_action_label: 'Xác nhận và đồng bộ',
            primary_action(values) { return mutate(frm, PR + 'sync_warehouse_inspection_from_purchase_receipt', {receipt_name: frm.doc.name, quantity_uom: values.quantity_uom}, dialog); }
        });
        return showDialog(dialog);
    }

    function refresh(frm) {
        const st = state(frm);
        // v16 reload_doc starts form refresh without awaiting async handlers.
        // During a mutation, share that read with the explicit verification;
        // otherwise one invalidates the other's ticket despite a valid write.
        if (st.busy && st.pendingRead && st.pendingName === frm.doc.name) {
            return st.pendingRead.then(s => {
                if (s && st.summary === s) paintSummary(frm, s);
                return s;
            });
        }
        const pending = refreshNow(frm);
        if (st.busy) {
            st.pendingRead = pending;
            st.pendingName = frm.doc.name;
            const clear = () => { if (st.pendingRead === pending) st.pendingRead = null; };
            pending.then(clear, clear);
        }
        return pending;
    }

    function paintSummary(frm, s) {
        const st = state(frm);
        // Native refresh_header resets/hides the dashboard while reload_doc's
        // async form handlers are still running. Reattach and show our section.
        if (!st.panel || !st.panel.closest('body').length) st.panel = frm.dashboard.add_section('', GROUP);
        st.panel.html(renderSummary(s));
        bindLinks(st.panel);
        if (typeof frm.dashboard.show === 'function') frm.dashboard.show();
    }

    async function refreshNow(frm) {
        const st = state(frm);
        const ticket = ++st.ticket;
        const name = frm.doc.name;
        st.summary = null;
        st.buttons = [];
        LABELS.concat(REUSE_LABEL).forEach(label => frm.remove_custom_button(label, GROUP));
        // Hide the raw native Link while waiting for document-specific PR rights.
        frm.set_df_property('purchase_receipt', 'hidden', 1);
        if (!st.panel || !st.panel.closest('body').length) st.panel = frm.dashboard.add_section('', GROUP);
        addButton(frm, 5, () => refresh(frm));
        if (frm.is_new() || frm.is_dirty()) {
            st.panel.html('<p>Lưu phiếu bằng Save trước khi kiểm đếm, tạo hoặc liên kết PR. Kế hoạch vẫn dùng các trường hiện có trên form.</p>');
            return null;
        }
        st.panel.html('<p>Đang đọc kết quả kiểm đếm và xác minh PR…</p>');
        try {
            const s = validateSummary(await request(API + 'get_warehouse_receipt_status', {receipt_name: name}), frm.doc.trade_case, name);
            if (ticket !== st.ticket || frm.doc.name !== name) return null;
            st.summary = s;
            paintSummary(frm, s);
            const p = s.permissions || {};
            // Keep the native raw Link hidden; show only the verified, permitted
            // link in this panel, without assigning frm.doc.purchase_receipt.
            if (p.write) addButton(frm, 0, () => inspectionDialog(frm));
            if (s.trade_type === 'Import') {
                if (p.create_pr) addButton(frm, 1, () => mutate(frm, PR + 'create_purchase_receipt_draft', {receipt_name: name}), s.purchase_receipt ? REUSE_LABEL : LABELS[1]);
                if (p.link_pr) addButton(frm, 2, () => linkDialog(frm));
                if (p.read_pr && s.purchase_receipt) addButton(frm, 3, () => frappe.set_route('Form', 'Purchase Receipt', s.purchase_receipt));
                if (p.write && p.read_pr && s.purchase_receipt_verification === 'VERIFIED_SUBMITTED' && s.purchase_receipt_docstatus === 1 && s.stock_receipt_effective === true) addButton(frm, 4, () => syncDialog(frm));
            }
            return s;
        } catch (error) {
            if (ticket === st.ticket && frm.doc.name === name) st.panel.html(`<p class="text-danger">${esc(error.message)} Không dùng dữ liệu cũ để xác nhận nhập kho.</p>`);
            return null;
        }
    }

    async function loadOverview(caseId, target) {
        try {
            const s = validateSummary(await request(API + 'get_case_warehouse_status', {case_id: caseId}), caseId);
            if (!target.isCurrent()) return;
            target.render(renderSummary(s, true), s.receiving_status || 'NOT READY');
        } catch (error) {
            if (target.isCurrent()) target.render(`<p class="text-danger">${esc(error.message)} Không đọc được Warehouse Readiness; không dùng dữ liệu demo hoặc snapshot cũ.</p>`, 'UNVERIFIED');
        }
    }

    root.LogisticsWarehouseUI = {refresh, loadOverview, renderSummary, bindLinks, request};
})(window, frappe);
