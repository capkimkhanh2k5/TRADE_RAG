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
        }
    }
});
