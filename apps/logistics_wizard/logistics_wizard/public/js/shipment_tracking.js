frappe.ui.form.on("Shipment Tracking", {
    refresh: function(frm) {
        if (!frm.is_new()) {
            let btn = frm.add_custom_button(__('Đồng bộ Tracking (Mô phỏng)'), function() {
                frappe.call({
                    method: 'logistics_wizard.api.sync_shipment_now',
                    args: {
                        shipment_name: frm.doc.name,
                        tracking_number: frm.doc.tracking_number || frm.doc.name
                    },
                    freeze: true,
                    freeze_message: __('Đang đồng bộ dữ liệu tracking...'),
                    callback: function(r) {
                        if (r.message) {
                            frappe.msgprint(__('Đã đồng bộ tracking và cập nhật trạng thái thành công!'));
                            frm.reload_doc();
                        }
                    }
                });
            }, __('Tracking'));
            btn.addClass('btn-primary');

            const renderGuardianHeadline = (res) => {
                if (!res) return;
                const pred = res.predictive_delay || {};
                const guard = res.free_time_guardian || {};
                const color = guard.at_risk ? 'red' : (pred.risk_level === 'High' ? 'orange' : 'blue');
                const predTxt = `Dự báo trễ: ${pred.predicted_delay_days ?? 0} ngày (${pred.risk_level || 'Low'})`;
                const guardTxt = (guard.message || '').trim();
                frm.dashboard.clear_headline();
                frm.dashboard.set_headline(
                    `<span style="font-weight:600;">${frappe.utils.escape_html(predTxt)}</span>${guardTxt ? ` — ${frappe.utils.escape_html(guardTxt)}` : ''}`,
                    color
                );
            };

            frappe.call({
                method: 'logistics_wizard.predictive_guardian.get_shipment_predictive_and_guardian',
                args: { shipment_name: frm.doc.name },
                callback: function(r) {
                    if (r && r.message) renderGuardianHeadline(r.message);
                }
            });

            frm.add_custom_button(__('Kiểm tra Dự báo & Free-time 48h'), function() {
                frappe.call({
                    method: 'logistics_wizard.predictive_guardian.get_shipment_predictive_and_guardian',
                    args: { shipment_name: frm.doc.name },
                    freeze: true,
                    callback: function(r) {
                        if (r && r.message) {
                            renderGuardianHeadline(r.message);
                            const pred = r.message.predictive_delay || {};
                            const guard = r.message.free_time_guardian || {};
                            const reasonsText = (pred.reasons || []).filter(Boolean).join('; ');
                            const reasonRow = reasonsText
                                ? `<p><b>Lý do:</b> ${frappe.utils.escape_html(reasonsText)}</p>`
                                : '';
                            frappe.msgprint({
                                title: __('Predictive Delay & Free-time Guardian'),
                                indicator: guard.at_risk ? 'red' : 'green',
                                message: `<p><b>Dự báo trễ:</b> ${pred.predicted_delay_days ?? 0} ngày (${frappe.utils.escape_html(pred.risk_level || 'Low')})</p>
                                          ${reasonRow}
                                          <p><b>Free-time DEM/DET:</b> ${frappe.utils.escape_html(guard.message || '')}</p>`
                            });
                        }
                    }
                });
            }, __('Tracking'));

            frm.add_custom_button(__('AI phân tích rủi ro & DEM/DET'), function() {
                frappe.call({
                    method: 'logistics_wizard.predictive_guardian.analyze_shipment_risk_ai',
                    args: { shipment_name: frm.doc.name },
                    freeze: true,
                    freeze_message: __('Đang phân tích rủi ro vận đơn & DEM/DET...'),
                    callback: function(r) {
                        const res = r && r.message;
                        if (!res) return;
                        renderGuardianHeadline(res);
                        const esc = frappe.utils.escape_html;
                        const pred = res.predictive_delay || {};
                        const guard = res.free_time_guardian || {};
                        const actions = res.recommended_actions || [];
                        const mapRoleDept = (role) => {
                            const r = String(role || '').toLowerCase();
                            if (r.includes('kho') || r.includes('warehouse')) return 'Warehouse';
                            if (r.includes('hải quan') || r.includes('customs')) return 'Customs';
                            if (r.includes('kế toán') || r.includes('accounting')) return 'Accounting';
                            if (r.includes('mua') || r.includes('procurement') || r.includes('purchasing')) return 'Procurement';
                            if (r.includes('quản lý') || r.includes('management')) return 'Management';
                            return 'Logistics';
                        };
                        const actionsHtml = actions.length
                            ? `<div style="margin-top:10px;">
                                <strong>Đầu việc phối hợp đề xuất (chưa tự động tạo):</strong>
                                <ul style="margin:6px 0 0 18px;padding:0;list-style:none;">${actions.map((a, idx) =>
                                    `<li style="margin-bottom:6px;display:flex;justify-content:space-between;align-items:flex-start;gap:8px;padding:6px 8px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;">
                                        <div><b>[${esc(a.urgency || 'Medium')}] ${esc(a.owner_role || '')}:</b> ${esc(a.title || '')}` +
                                        (a.rationale ? ` — <span style="color:#475569;">${esc(a.rationale)}</span>` : '') +
                                        `</div>
                                        <button type="button" class="btn btn-xs btn-default lw-trk-create-action" data-idx="${idx}" style="white-space:nowrap;"><i class="fa fa-plus-square-o"></i> Soạn việc</button>
                                    </li>`
                                ).join('')}</ul>
                               </div>`
                            : '';
                        const toolbarHtml = `<div style="margin-top:10px;display:flex;justify-content:flex-end;gap:8px;flex-wrap:wrap;">
                            <button type="button" class="btn btn-xs btn-default lw-trk-create-exc"><i class="fa fa-exclamation-triangle"></i> Tạo cảnh báo DEM/DET (Nháp)</button>
                            ${res.partner_message_draft ? '<button type="button" class="btn btn-xs btn-default lw-trk-mailto"><i class="fa fa-envelope-o"></i> Mở Email nháp</button>' : ''}
                        </div>`;
                        const bannerColor = guard.at_risk ? '#991b1b' : (pred.risk_level === 'High' ? '#92400e' : '#0f766e');
                        const bannerBg = guard.at_risk ? '#fef2f2' : (pred.risk_level === 'High' ? '#fffbeb' : '#f0fdfa');
                        const d = new frappe.ui.Dialog({
                            title: __('AI Control Tower — Phân tích Rủi ro & DEM/DET'),
                            size: 'large',
                            fields: [
                                {
                                    fieldname: 'summary_area',
                                    fieldtype: 'HTML',
                                    options: `<div style="padding:10px 12px;border-radius:6px;background:${bannerBg};border:1px solid #cbd5e1;color:${bannerColor};margin-bottom:10px;">
                                        <div><b>Dự báo trễ:</b> ${pred.predicted_delay_days ?? 0} ngày (${esc(pred.risk_level || 'Low')}) &bull; <b>DEM/DET:</b> ${esc(guard.message || '')}</div>
                                    </div>
                                    <div style="font-size:13px;line-height:1.55;color:#1e293b;">${res.analysis_html || ''}</div>
                                    ${actionsHtml}${toolbarHtml}`
                                },
                                {
                                    fieldname: 'partner_message_draft',
                                    fieldtype: 'Small Text',
                                    label: __('Tin nhắn nháp gửi hãng tàu / Forwarder (kiểm tra trước khi gửi)'),
                                    default: res.partner_message_draft || ''
                                }
                            ],
                            primary_action_label: __('Sao chép tin nhắn nháp'),
                            primary_action(values) {
                                const draft = (values && values.partner_message_draft || '').trim();
                                if (!draft) {
                                    frappe.msgprint(__('Chưa có nội dung tin nhắn nháp để sao chép.'));
                                    return;
                                }
                                if (frappe.utils && frappe.utils.copy_to_clipboard) {
                                    frappe.utils.copy_to_clipboard(draft);
                                }
                                frappe.show_alert({ message: __('Đã sao chép tin nhắn nháp'), indicator: 'green' });
                            }
                        });
                        d.show();
                        const $w = d.fields_dict.summary_area.$wrapper;
                        const caseId = res.trade_case || frm.doc.trade_case || '';
                        $w.find('.lw-trk-create-action').on('click', async function() {
                            const act = actions[Number($(this).attr('data-idx'))];
                            if (!act) return;
                            await frappe.require('exception_operations.bundle.js');
                            window.LogisticsExceptionUI.newAction(caseId, null, {
                                action_title: act.title || '',
                                department: mapRoleDept(act.owner_role),
                                priority: ['Low', 'Medium', 'High', 'Urgent'].includes(act.urgency) ? act.urgency : 'Medium',
                                notes: act.rationale || ''
                            });
                        });
                        $w.find('.lw-trk-create-exc').on('click', function() {
                            frappe.new_doc('Shipment Exception', {
                                trade_case: caseId || undefined,
                                shipment_tracking: frm.doc.name,
                                exception_type: 'Delay',
                                severity: (guard.at_risk || pred.risk_level === 'High') ? 'High' : 'Warning',
                                title: `Cảnh báo rủi ro hành trình / DEM-DET (${frm.doc.name})`.slice(0, 140),
                                description: `${pred.predicted_delay_days ?? 0} ngày (${pred.risk_level || 'Low'}) — ${guard.message || ''}`
                            });
                        });
                        $w.find('.lw-trk-mailto').on('click', function() {
                            const draft = (d.get_value('partner_message_draft') || res.partner_message_draft || '').trim();
                            const subj = encodeURIComponent(`[DEM/DET & Schedule Follow-up] ${frm.doc.tracking_number || frm.doc.name}`);
                            const body = encodeURIComponent(draft);
                            window.open(`mailto:?subject=${subj}&body=${body}`, '_blank');
                        });
                    }
                });
            }, __('Tracking'));
        }
    }
});
