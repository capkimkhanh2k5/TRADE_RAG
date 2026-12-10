/* M5 Desk presentation. Counts, permissions and verification come from the server. */
(function (root, frappe) {
    'use strict';
    const API = 'logistics_wizard.warehouse_engine.api.';
    const PR = 'logistics_wizard.warehouse_engine.purchase_receipt.';
    const GROUP = 'Kho & PR';
    const LABELS = ['Kiểm đếm hàng', 'Tạo / tìm PR nháp', 'Liên kết PR có sẵn', 'Mở Purchase Receipt', 'Đồng bộ từ PR', 'Làm mới xác minh'];
    const APPROVE_LABEL = 'Chấp thuận phương án chênh lệch';
    const REUSE_LABEL = 'Kiểm tra / dùng lại PR đang liên kết';
    const STATES = {
        NOT_LINKED: 'Chưa liên kết PR', DRAFT: 'PR bản nháp — chưa có hiệu lực',
        VERIFIED_SUBMITTED: 'PR đã duyệt — đã xác minh', CANCELLED: 'PR đã hủy — không còn hiệu lực',
        UNVERIFIED: 'Chưa xác minh được PR'
    };
    const RECEIVING_LABELS = {
        'NOT READY': 'Chưa kiểm đếm',
        'IN PROGRESS': 'Đang kiểm đếm',
        'COMPLETED': 'Đã kiểm đếm đủ',
        'DISCREPANCY': 'Đã kiểm đếm — có chênh lệch'
    };
    const DOCSTATUS_LABELS = {0: 'Bản nháp', 1: 'Đã duyệt', 2: 'Đã hủy'};
    const formatDiscrepancyText = text => {
        const raw = String(text || '');
        const m = raw.match(/DISCREPANCY DETECTED\s*\(Expected:\s*([^/]+)\/\s*Received:\s*([^/]+)\/\s*Missing:\s*([^/]+)\/\s*Damaged:\s*([^)]+)\)/i);
        if (m) return `Phát hiện chênh lệch kiểm đếm: Dự kiến ${m[1].trim()} · Thực nhận ${m[2].trim()} · Thiếu ${m[3].trim()} · Hỏng ${m[4].trim()}`;
        return raw;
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
                        } else if (data.success === false && !data.selection_required && !data.rejected_warehouse_required) {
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
        const scope = latest ? '<p class="text-muted" style="font-size:11.5px;margin-bottom:8px;">Phiếu kho mới nhất của Case (chưa kết luận tổng mọi đợt nhận nếu có nhiều phiếu).</p>' : '';
        if (!s.has_receipt) return scope + '<p class="text-muted">Chưa có phiếu tiếp nhận kho. Mở danh sách Trade Warehouse Receipt để lập phiếu.</p>';
        const row = (key, value) => `<tr><td class="tc-kv-key">${key}</td><td class="tc-kv-val">${value}</td></tr>`;
        const recovery = s.discrepancy_resolution || {};
        const prLink = s.permissions && s.permissions.read_pr ? link('Purchase Receipt', s.purchase_receipt) : '—';

        // 1. Ba chiều trạng thái tách bạch (Kiểm đếm vật lý | Xử lý chênh lệch | Hiệu lực nhập kho PR)
        const physicalCls = s.receiving_status === 'COMPLETED' ? 'ok' : (s.discrepancy_alert ? 'warn' : (s.receiving_status === 'IN PROGRESS' ? 'warn' : ''));
        const physicalText = s.discrepancy_alert
            ? 'Đã kiểm đếm thực tế (ghi nhận chênh lệch)'
            : (s.inspection_completed ? 'Đã kiểm đếm đủ' : (RECEIVING_LABELS[s.receiving_status] || 'Chưa kiểm đếm'));
        const resolveCls = !s.discrepancy_alert ? 'ok' : (s.discrepancy_resolved ? 'ok' : 'danger');
        const resolveText = !s.discrepancy_alert
            ? 'Không có chênh lệch'
            : (recovery.label || (s.discrepancy_resolved ? 'Đã chấp thuận phương án' : 'Chưa chấp thuận phương án'));
        const prCls = s.stock_receipt_effective === true ? 'ok' : 'warn';
        const prText = s.stock_receipt_effective === true
            ? ('Đã nhập kho hợp lệ' + (s.purchase_receipt ? ` (${esc(s.purchase_receipt)})` : ''))
            : (STATES[s.purchase_receipt_verification] || STATES.UNVERIFIED);

        const statusStrip = `<div class="m5-status-row">
            <div class="m5-status-pill ${physicalCls}"><div class="m5-status-pill-title">Kiểm đếm vật lý</div><div>${esc(physicalText)}</div></div>
            <div class="m5-status-pill ${resolveCls}"><div class="m5-status-pill-title">Xử lý chênh lệch</div><div>${esc(resolveText)}</div></div>
            <div class="m5-status-pill ${prCls}"><div class="m5-status-pill-title">Hiệu lực nhập kho</div><div>${prText}</div></div>
        </div>`;

        const warning = s.inspection_completed && !s.stock_receipt_effective
            ? '<div class="tc-urgent-doc-alert">Đã kiểm đếm xong nhưng chưa có PR đã duyệt để ghi nhận hiệu lực nhập kho.</div>' : '';
        const discrepancy = s.discrepancy_alert
            ? `<div class="tc-urgent-doc-alert">${esc(formatDiscrepancyText(s.discrepancy_details) || 'Phát hiện chênh lệch trên phiếu kho.')}${recovery.reason ? '<div style="margin-top:4px;font-weight:400">' + esc(recovery.reason) + '</div>' : ''}</div>` : '';

        // 2. Bảng 6 chỉ số số lượng tách riêng
        const numOrDash = v => v == null ? '—' : esc(v);
        const qtyGrid = `<div class="m5-qty-grid">
            <div class="m5-qty-box"><div class="m5-qty-label">Dự kiến</div><div class="m5-qty-val">${numOrDash(s.expected_qty)}</div></div>
            <div class="m5-qty-box"><div class="m5-qty-label">Thực nhận</div><div class="m5-qty-val">${numOrDash(s.received_qty)}</div></div>
            <div class="m5-qty-box ${Number(s.missing_qty || 0) > 0 ? 'danger' : ''}"><div class="m5-qty-label">Thiếu</div><div class="m5-qty-val">${s.received_qty == null ? '—' : numOrDash(s.missing_qty)}</div></div>
            <div class="m5-qty-box ${Number(s.excess_qty || 0) > 0 ? 'warn' : ''}"><div class="m5-qty-label">Thừa</div><div class="m5-qty-val">${s.received_qty == null ? '—' : numOrDash(s.excess_qty)}</div></div>
            <div class="m5-qty-box ${Number(s.damaged_qty || 0) > 0 ? 'danger' : ''}"><div class="m5-qty-label">Hỏng</div><div class="m5-qty-val">${s.received_qty == null ? '—' : numOrDash(s.damaged_qty)}</div></div>
            <div class="m5-qty-box ${s.accepted_qty != null && Number(s.accepted_qty) > 0 ? 'ok' : ''}"><div class="m5-qty-label">Hàng đạt</div><div class="m5-qty-val">${numOrDash(s.accepted_qty)}</div></div>
        </div>`;

        // 3. Phân tách rõ nghĩa vụ PO chưa ghi nhận nhập kho (PR ERPNext) và số thiếu vật lý khi kiểm đếm
        let obligationHtml = '';
        const remaining = s.po_remaining_qty ?? recovery.po_remaining_qty;
        if (remaining != null) {
            const rem = Number(remaining);
            const hasPhysicalGap = Number(s.missing_qty || 0) > 0 || Number(s.damaged_qty || 0) > 0;
            const gapNote = hasPhysicalGap
                ? ` <span class="text-muted">(Chỉ số kế toán PR/PO — tách biệt với số thiếu vật lý <strong>${qty(s.missing_qty || 0)}</strong>${Number(s.damaged_qty || 0) > 0 ? `, hỏng <strong>${qty(s.damaged_qty)}</strong>` : ''} ở bảng kiểm đếm trên${!s.stock_receipt_effective ? ' do chưa lập PR nhập kho' : ''}.)</span>`
                : '';
            if ((s.po_status || recovery.po_status) === 'Closed') {
                const unreceived = s.po_unreceived_qty ?? recovery.po_unreceived_qty;
                const uom = s.stock_uom || recovery.stock_uom;
                obligationHtml = `<div class="m5-obligation-banner"><strong>PO đã đóng.</strong> Ghi nhận <strong>${unreceived == null ? 'Chưa xác minh' : qty(unreceived)}</strong> ${esc(uom === 'Nos' ? 'sản phẩm' : (uom || 'đơn vị'))} chưa nhập theo đơn đặt mua ban đầu; không còn nghĩa vụ giao bổ sung.${gapNote}</div>`;
            } else if (rem > 0) {
                obligationHtml = `<div class="m5-obligation-banner warn"><strong>Nghĩa vụ PO chưa ghi nhận nhập kho (theo PR ERPNext):</strong> Còn <strong>${qty(rem)}</strong> đơn vị chưa hạch toán qua PR Submitted. Tiếp tục theo dõi giao bổ sung; không tự đóng PO.${gapNote}</div>`;
            } else if (s.stock_receipt_effective) {
                obligationHtml = `<div class="m5-obligation-banner"><strong>Nghĩa vụ PO chưa ghi nhận nhập kho (theo PR ERPNext):</strong> Đã đối soát đủ trên PR đã duyệt (0 đơn vị còn lại).${gapNote}</div>`;
            } else {
                obligationHtml = `<div class="m5-obligation-banner warn"><strong>Nghĩa vụ PO chưa ghi nhận nhập kho (theo PR ERPNext):</strong> Chưa đối soát trên PR đã duyệt; tiếp tục theo dõi phần chênh lệch vật lý và nghĩa vụ PO.${gapNote}</div>`;
            }
        }

        return scope + statusStrip + warning + discrepancy + qtyGrid + obligationHtml + `<table class="tc-kv-table table table-bordered" style="margin-bottom:6px">
            ${row('Niêm phong container', s.container_seal_intact === true ? 'Còn nguyên vẹn' : s.container_seal_intact === false ? 'Niêm phong bất thường' : 'Chưa xác định')}
            ${row('Purchase Receipt', prLink + ' — ' + esc(STATES[s.purchase_receipt_verification] || STATES.UNVERIFIED))}
            ${(s.case_purchase_receipts || []).filter(pr => !pr.linked_to_warehouse).map(pr => row('PR tìm thấy theo PO (chỉ tra cứu)', link('Purchase Receipt', pr.name) + ' — ' + esc(pr.label) + '<div class="text-muted">Không phải bằng chứng phiếu kho đã nhập hàng.</div>')).join('')}
        </table><details class="m5-receiving-details"><summary>Chi tiết kế hoạch và bằng chứng</summary><table class="tc-kv-table table table-bordered">
            ${row('Phiếu kho', link('Trade Warehouse Receipt', s.receipt_name))}
            ${row('Trade Case / PO', link('Trade Case', s.case_id) + ' / ' + link('Purchase Order', s.purchase_order))}
            ${row('Shipment Tracking', link('Shipment Tracking', s.shipment_tracking))}
            ${row('Kho / đội tiếp nhận', esc(s.warehouse || '—') + ' / ' + esc(s.receiving_team || '—'))}
            ${row('Mặt bằng kho', s.space_reserved === true ? 'Đã bố trí' : (s.space_reserved === false ? 'Chưa bố trí' : 'Chưa xác định'))}
            ${row('Ngày dự kiến / thực tế', esc(s.expected_arrival || '—') + ' / ' + esc(s.actual_arrival || '—'))}
            ${row('Người / thời điểm kiểm đếm', esc(s.inspected_by || '—') + ' / ' + esc(s.inspected_at || '—'))}
            ${row('Trạng thái PR', s.purchase_receipt_docstatus == null ? 'Chưa xác minh' : esc(DOCSTATUS_LABELS[s.purchase_receipt_docstatus] ?? s.purchase_receipt_docstatus))}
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
        if (frm.is_new() || frm.is_dirty()) fail('Hãy nhấn Lưu để lưu phiếu hợp lệ trước khi thực hiện thao tác kho / PR.');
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
            if (result.rejected_warehouse_required) {
                if (result.success !== false) fail('Phản hồi chọn kho hàng hỏng không hợp lệ.');
                rejectedWarehouseDialog(frm, result);
                return;
            }
            if (result.success !== true || (method.startsWith(PR) && method !== PR + 'sync_warehouse_inspection_from_purchase_receipt' && (typeof result.purchase_receipt !== 'string' || !result.purchase_receipt.trim()))) fail('Máy chủ chưa xác nhận chứng từ / thao tác thành công.');
            confirmed = true;
            st.summary = null;
            if (dialog) dialog.hide();
            await frm.reload_doc();
            const fresh = await refresh(frm);
            if (!fresh) fail('Máy chủ đã xác nhận thao tác; chưa đọc lại được phiếu. Hãy làm mới xác minh.');
            const message = method.endsWith('approve_discrepancy') ? 'Đã chấp thuận phương án; không tự duyệt PR hoặc đóng sự cố.' : result.purchase_receipt
                ? (result.reused ? 'Đang sử dụng PR hiện hữu: ' : (method === PR + 'create_purchase_receipt_draft' ? 'Đã tạo PR bản nháp: ' : 'Đã liên kết PR: ')) + result.purchase_receipt
                : 'Máy chủ đã xác nhận kết quả kiểm đếm. Xem chi tiết và chênh lệch trên phiếu.';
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

    function inspectionDialog(frm, finalize = false) {
        const s = state(frm).summary;
        const dialog = new frappe.ui.Dialog({
            title: 'Ghi kết quả kiểm đếm thực tế',
            fields: [
                {fieldname: 'received_qty', fieldtype: 'Float', label: 'Tổng thực nhận (gồm hàng hỏng)', default: s.received_qty == null ? undefined : s.received_qty, reqd: 1},
                {fieldname: 'damaged_qty', fieldtype: 'Float', label: 'Hàng hư hỏng đã xác định', default: s.damaged_qty},
                {fieldname: 'container_seal_intact', fieldtype: 'Check', label: 'Niêm phong còn nguyên vẹn', default: s.container_seal_intact ? 1 : 0},
                {fieldname: 'actual_arrival', fieldtype: 'Date', label: 'Ngày thực tế về kho', default: s.actual_arrival},
                {fieldname: 'remarks', fieldtype: 'Small Text', label: 'Ghi chú', default: frm.doc.remarks},
                {fieldname: 'count_confirmed', fieldtype: 'Check', label: 'Tôi đã kiểm đếm thực tế, kể cả khi thực nhận bằng 0', default: 0},
                {fieldname: 'finalize_if_clean', fieldtype: 'Check', label: 'Hoàn tất kiểm đếm nếu kết quả hợp lệ (chưa ghi sổ kho)', default: finalize ? 1 : 0}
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
            title: 'Đồng bộ kiểm đếm từ PR đã duyệt',
            fields: [
                {fieldtype: 'HTML', options: '<p>Chọn đơn vị tính tồn kho (UOM) của các số tổng hiện có trên phiếu kho. Chỉ đồng bộ một PR, mọi dòng phải cùng một UOM tồn kho. Nếu có nhiều UOM, có số lượng bị từ chối hoặc đã ghi nhận hàng hỏng thì phải kiểm đếm thủ công; không tự quy đổi hàng từ chối thành hàng hỏng và không mặc định đủ cho từng dòng PO.</p>'},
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
        frm.remove_custom_button('AI hỗ trợ tiếp nhận',GROUP);
        LABELS.concat(REUSE_LABEL, APPROVE_LABEL).forEach(label => frm.remove_custom_button(label, GROUP));
        // Hide the raw native Link while waiting for document-specific PR rights.
        frm.set_df_property('purchase_receipt', 'hidden', 1);
        if (!st.panel || !st.panel.closest('body').length) st.panel = frm.dashboard.add_section('', GROUP);
        addButton(frm, 5, () => refresh(frm));
        if (frm.is_new() || frm.is_dirty()) {
            st.panel.html('<p>Nhấn Lưu trước khi kiểm đếm, tạo hoặc liên kết PR. Phần kế hoạch vẫn dùng các trường hiện có trên biểu mẫu.</p>');
            return null;
        }
        st.panel.html('<p>Đang đọc kết quả kiểm đếm và xác minh PR…</p>');
        try {
            const s = validateSummary(await request(API + 'get_warehouse_receipt_status', {receipt_name: name}), frm.doc.trade_case, name);
            if (ticket !== st.ticket || frm.doc.name !== name) return null;
            st.summary = s;
            frm.add_custom_button('AI hỗ trợ tiếp nhận',()=>root.LogisticsBusinessAI.open('warehouse',frm.doc.trade_case,frm.doc.name),GROUP);
            paintSummary(frm, s);
            const p = s.permissions || {};
            // Keep the native raw Link hidden; show only the verified, permitted
            // link in this panel, without assigning frm.doc.purchase_receipt.
            if (p.write) addButton(frm, 0, () => openInspection(frm));
            if (s.discrepancy_alert && s.discrepancy_resolution?.can_approve) {
                const button = frm.add_custom_button(APPROVE_LABEL, () => approvalDialog(frm), GROUP);
                if (button?.prop) st.buttons.push(button);
            }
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
        const $whHdr = target.$el
            ? target.$el('#tc-warehouse-card .tc-card-header')
            : (target.wrapper ? root.jQuery(target.wrapper).find('#tc-warehouse-card .tc-card-header') : root.jQuery('#tc-warehouse-card .tc-card-header'));
        if (target.isExport) {
            if ($whHdr && $whHdr.length) $whHdr.find('[data-business-ai]').remove();
            target.render('<p class="text-muted" style="margin:4px 0;">Không áp dụng cho hồ sơ xuất khẩu (chỉ áp dụng cho lô nhập khẩu).</p>', 'Không áp dụng');
            return;
        }
        try {
            const s = validateSummary(await request(API + 'get_case_warehouse_status', {case_id: caseId}), caseId);
            if (!target.isCurrent()) return;
            if (String(s.trade_type || '').toLowerCase() === 'export' && !s.has_receipt) {
                if ($whHdr && $whHdr.length) $whHdr.find('[data-business-ai]').remove();
                target.render('<p class="text-muted" style="margin:4px 0;">Không áp dụng cho hồ sơ xuất khẩu (chỉ áp dụng cho lô nhập khẩu).</p>', 'Không áp dụng');
                return;
            }
            const toolbar = root.LogisticsBusinessAI ? root.LogisticsBusinessAI.controls('warehouse', caseId, s.receipt_name || '', target.steps || [], {closed: Boolean(target.closed), hideAi: true}) : '';
            if (root.LogisticsBusinessAI && root.LogisticsBusinessAI.mountHeaderButton) {
                root.LogisticsBusinessAI.mountHeaderButton(
                    $whHdr,
                    root.LogisticsBusinessAI.button('warehouse', caseId, s.receipt_name || '', 'AI', {closed: Boolean(target.closed), title: 'AI hỗ trợ tiếp nhận & xử lý chênh lệch kho'})
                );
            }
            const badgeText = s.discrepancy_alert
                ? (s.discrepancy_resolved ? 'Chênh lệch — Đã duyệt phương án' : 'Có chênh lệch — Chờ xử lý')
                : (RECEIVING_LABELS[s.receiving_status] || s.receiving_status || 'Chưa kiểm đếm');
            target.render(toolbar + renderSummary(s, true), badgeText);
        } catch (error) {
            if (target.isCurrent()) target.render(`<p class="text-danger">${esc(error.message)} Không đọc được trạng thái sẵn sàng kho; không dùng dữ liệu mẫu hoặc bản lưu cũ.</p>`, 'Chưa xác minh');
        }
    }

    function rejectedWarehouseDialog(frm, info = {}) {
        const company = state(frm).summary?.company;
        if (!company) fail('Hãy làm mới xác minh để xác định công ty của hồ sơ trước khi chọn kho cách ly.');
        const dialog = new frappe.ui.Dialog({
            title: 'Chọn kho cách ly / hàng hỏng để lập PR nháp',
            fields: [
                {fieldtype: 'HTML', options: `<p>Phiếu kiểm đếm có <strong>${esc(info.rejected_qty || 0)}</strong> hàng hỏng (đạt: <strong>${esc(info.accepted_qty || 0)}</strong>). Chọn kho cách ly / hàng hỏng để điền đúng PR nháp theo kết quả kiểm đếm.</p>`},
                {fieldname: 'rejected_warehouse', fieldtype: 'Link', options: 'Warehouse', label: 'Kho cách ly / hàng hỏng', reqd: 1,
                    get_query: () => ({filters: {company, is_group: 0, disabled: 0}})}
            ],
            primary_action_label: 'Tạo PR nháp theo kiểm đếm',
            primary_action(values) {
                if (!values.rejected_warehouse || values.rejected_warehouse === info.warehouse) {
                    errorMessage(new Error('Chọn kho hàng hỏng hợp lệ khác với kho hàng đạt.'));
                    return;
                }
                return mutate(frm, PR + 'create_purchase_receipt_draft', {receipt_name: frm.doc.name, rejected_warehouse: values.rejected_warehouse}, dialog);
            }
        });
        return showDialog(dialog);
    }

    function approvalDialog(frm, notes = '') {
        saved(frm);
        const s = state(frm).summary;
        const fileNameMap = Object.fromEntries((s.attached_evidence_files || []).map(f => [f.name, f.file_name]));
        const initialFileName = s.resolution_evidence_name || fileNameMap[frm.doc.resolution_evidence] || '';
        const dialog = new frappe.ui.Dialog({
            title: 'Chấp thuận phương án xử lý chênh lệch',
            fields: [
                {fieldname: 'ai_draft_notice', fieldtype: 'HTML', options: notes ? '<div class="alert alert-info">Nội dung AI đã điền vào ô Kết quả xử lý bên dưới. Bạn có thể chỉnh sửa; chưa có dữ liệu nào được lưu hoặc chấp thuận.</div>' : ''},
                {fieldname: 'conditions', fieldtype: 'HTML', options: '<div class="alert alert-warning"><strong>Điều kiện cần hoàn tất:</strong> ' + esc(s.discrepancy_resolution?.reason || 'Hoàn thành công việc, PR khớp kiểm đếm và biên bản.') + '<div style="margin-top:8px"><button type="button" class="btn btn-xs btn-default" data-draft-next="actions">Mở công việc cần hoàn tất</button> <button type="button" class="btn btn-xs btn-default" data-draft-next="pr">Chuẩn bị / liên kết PR</button> <button type="button" class="btn btn-xs btn-default" data-draft-next="evidence">Đính kèm biên bản trên phiếu kho</button></div></div>'},
                {fieldname: 'plan', fieldtype: 'HTML', options: '<p>Nhập hàng đạt, cách ly hàng hỏng, giữ nghĩa vụ còn thiếu trên PO. Giữ nguyên kiểm đếm gốc. Chuẩn bị PR đúng số lượng trên biểu mẫu ERPNext; đính kèm biên bản vào phiếu kho bằng mục Tệp đính kèm.</p>'},
                {fieldname: 'purchase_receipt', fieldtype: 'Link', options: 'Purchase Receipt', label: 'PR thực hiện phương án', reqd: 1, default: s.purchase_receipt},
                {fieldname: 'stock_uom', fieldtype: 'Link', options: 'UOM', label: 'Xác nhận đơn vị tồn kho của số kiểm đếm', reqd: 1, default: frm.doc.resolution_stock_uom || s.stock_uom},
                {fieldname: 'reason', fieldtype: 'Small Text', label: 'Lý do chấp thuận nhận thiếu / cách ly hàng hỏng', reqd: 1, default: frm.doc.resolution_reason},
                {fieldname: 'result_notes', fieldtype: 'Small Text', label: 'Kết quả xử lý và kế hoạch theo dõi phần thiếu trên PO', reqd: 1, default: notes || frm.doc.resolution_result},
                {fieldname: 'evidence', fieldtype: 'Link', options: 'File', label: 'Biên bản đính kèm đúng phiếu kho', reqd: 1, default: frm.doc.resolution_evidence,
                    description: initialFileName ? ('Tệp đã chọn: ' + esc(initialFileName)) : 'Chọn tệp đã đính kèm đúng phiếu kho (tên tệp sẽ hiển thị ngay tại đây).',
                    get_query: () => ({filters: {attached_to_doctype: frm.doctype, attached_to_name: frm.doc.name}})}
            ],
            primary_action_label: 'Chấp thuận phương án',
            primary_action(values) {
                return mutate(frm, 'logistics_wizard.warehouse_engine.discrepancy.approve_discrepancy', {receipt_name: frm.doc.name, ...values}, dialog);
            }
        });
        const updateEvidenceLabel = async () => {
            const val = dialog.get_value('evidence');
            const f = dialog.fields_dict.evidence;
            if (!f) return;
            if (!val) {
                f.set_description('Chọn tệp đã đính kèm đúng phiếu kho (tên tệp sẽ hiển thị ngay tại đây).');
                return;
            }
            if (fileNameMap[val]) {
                f.set_description('Tệp đã chọn: ' + esc(fileNameMap[val]));
                return;
            }
            try {
                const r = await frappe.db.get_value('File', val, 'file_name');
                const fn = r && r.message && r.message.file_name;
                if (fn) {
                    fileNameMap[val] = fn;
                    f.set_description('Tệp đã chọn: ' + esc(fn));
                }
            } catch (_) {}
        };
        if (dialog.fields_dict.evidence) {
            dialog.fields_dict.evidence.df.onchange = () => updateEvidenceLabel();
        }
        dialog.$wrapper.on('click', '[data-draft-next]', async function() {
            const target = this.getAttribute('data-draft-next');
            dialog.hide();
            if (target === 'actions') {
                await frappe.require('business_ai.bundle.js');
                await root.LogisticsBusinessAI.execute({kind:'section',case_id:frm.doc.trade_case,section:'tc-actions-body'});
            } else if (target === 'pr') {
                if (s.purchase_receipt) await frappe.set_route('Form','Purchase Receipt',s.purchase_receipt);
                else linkDialog(frm);
            } else {
                frm.attachments?.new_attachment();
            }
        });
        return showDialog(dialog);
    }

    async function openInspection(frm, finalize = false) {
        saved(frm);
        await refreshNow(frm);
        if (!state(frm).summary) return;
        if (state(frm).summary.discrepancy_alert) {
            frappe.msgprint('Giữ nguyên số kiểm đếm gốc. Hoàn tất công việc của Trưởng kho và Phụ trách bảo hiểm, chuẩn bị PR hàng đạt/hỏng cùng biên bản, sau đó dùng Chấp thuận phương án chênh lệch. Chỉ khi PR và sổ kho khớp phương án mới được xác nhận xử lý sự cố.');
            return;
        }
        return inspectionDialog(frm, finalize);
    }
    async function draftHandling(frm,notes){
        saved(frm);
        await refreshNow(frm);
        const summary=state(frm).summary;
        if(!summary)throw new Error('Không xác minh được phiếu kho hiện tại.');
        if(summary.discrepancy_alert && !summary.discrepancy_resolved && summary.discrepancy_resolution?.can_approve){
            return approvalDialog(frm,notes);
        }
        const dialog = new frappe.ui.Dialog({title:'Nội dung AI đề xuất — chưa lưu', fields:[
            {fieldname:'conditions',fieldtype:'HTML',options:'<p>'+esc(summary.discrepancy_resolution?.reason || 'Kiểm tra quyền và điều kiện xử lý trên phiếu kho.')+'</p>'},
            {fieldname:'notes',fieldtype:'Small Text',label:'Phương án đề xuất (có thể chỉnh sửa)',default:notes}
        ],primary_action_label:'Điền vào ghi chú phiếu kho',primary_action:async values=>{await frm.set_value('remarks',values.notes);dialog.hide();}});
        return showDialog(dialog);
    }
    root.LogisticsWarehouseUI = {refresh, loadOverview, renderSummary, bindLinks, request, openInspection,draftHandling};
})(window, frappe);
