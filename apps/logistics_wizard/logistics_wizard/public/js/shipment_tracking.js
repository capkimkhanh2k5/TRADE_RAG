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
                const guardTxt = guard.message || '';
                frm.dashboard.clear_headline();
                frm.dashboard.set_headline(
                    `<span style="font-weight:600;">${frappe.utils.escape_html(predTxt)}</span> &bull; ${frappe.utils.escape_html(guardTxt)}`,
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
                            frappe.msgprint({
                                title: __('Predictive Delay & Free-time Guardian'),
                                indicator: guard.at_risk ? 'red' : 'green',
                                message: `<p><b>Dự báo trễ:</b> ${pred.predicted_delay_days ?? 0} ngày (${frappe.utils.escape_html(pred.risk_level || 'Low')})</p>
                                          <p><b>Lý do:</b> ${frappe.utils.escape_html((pred.reasons || []).join('; '))}</p>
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
                        const actionsHtml = actions.length
                            ? `<div style="margin-top:10px;">
                                <strong>Đầu việc phối hợp đề xuất (chưa tự động tạo):</strong>
                                <ul style="margin:6px 0 0 18px;padding:0;">${actions.map(a =>
                                    `<li style="margin-bottom:4px;"><b>[${esc(a.urgency || 'Medium')}] ${esc(a.owner_role || '')}:</b> ${esc(a.title || '')}` +
                                    (a.rationale ? ` — <span style="color:#475569;">${esc(a.rationale)}</span>` : '') +
                                    `</li>`
                                ).join('')}</ul>
                               </div>`
                            : '';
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
                                    ${actionsHtml}`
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
                    }
                });
            }, __('Tracking'));
        }
    }
});
