// Copyright (c) 2026, Logistics Wizard and contributors
// For license information, please see license.txt

frappe.ui.form.on("Trade Case", {
    async refresh(frm) {
        if (!frm.is_new()) {
            const name = frm.doc.name;
            frm._critical_transition_check = (frm._critical_transition_check || 0) + 1;
            const ticket = frm._critical_transition_check;
            try {
                const result = await frappe.xcall("logistics_wizard.stage_gate.get_case_transition_status", { case_id: name });
                if (frm.doc.name !== name || ticket !== frm._critical_transition_check) return;
                frm.set_df_property("current_stage", "read_only", Boolean(result.blocked));
                if (result.blocked) frm.set_intro(frappe.utils.escape_html(result.reason), "red");
                else frm.set_intro("");
            } catch (error) {
                if (frm.doc.name !== name || ticket !== frm._critical_transition_check) return;
                frm.set_df_property("current_stage", "read_only", 1);
                frm.set_intro("Chưa xác minh được điều kiện chuyển chặng. Làm mới để thử lại.", "orange");
            }
        }

        frm.add_custom_button(__("Nhập từ Hợp đồng / PO (AI)"), () => {
            const sessionKey = `contract_onboard:${frm.doc.name || "new"}`;
            const openDlg = () => {
                const d = new frappe.ui.Dialog({
                    title: __("Smart Case Onboarding (Đọc Hợp đồng / PO)"),
                    static: true,
                    fields: [
                        {
                            fieldname: "contract_file",
                            fieldtype: "Attach",
                            label: __("File Hợp đồng / PO (PDF hoặc TXT)")
                        },
                        {
                            fieldname: "raw_text",
                            fieldtype: "Small Text",
                            label: __("Hoặc dán nội dung hợp đồng / PO")
                        }
                    ],
                    primary_action_label: __("Trích xuất thông tin"),
                    primary_action(values) {
                        if (!values.contract_file && !(values.raw_text || "").trim()) {
                            frappe.msgprint(__("Vui lòng đính kèm file hoặc dán nội dung hợp đồng."));
                            return;
                        }
                        frappe.call({
                            method: "logistics_wizard.trade_case_ai.parse_contract_for_trade_case",
                            args: {
                                file_url: values.contract_file || "",
                                raw_text: values.raw_text || ""
                            },
                            freeze: true,
                            freeze_message: __("AI đang đọc và bóc tách hợp đồng..."),
                            callback(r) {
                                const res = r && r.message;
                                if (!res || !res.ok) {
                                    frappe.msgprint({
                                        title: __("Không thể bóc tách hợp đồng"),
                                        indicator: "red",
                                        message: (res && res.error) || __("Lỗi không xác định.")
                                    });
                                    return;
                                }
                                const f = res.fields || {};
                                const setIfField = (fieldname, val) => {
                                    if (val !== undefined && val !== null && val !== "" && frm.fields_dict[fieldname]) {
                                        frm.set_value(fieldname, val);
                                    }
                                };
                                setIfField("trade_type", f.trade_type);
                                setIfField("incoterm", f.incoterm);
                                setIfField("shipping_mode", f.shipping_mode);
                                setIfField("mode", f.shipping_mode);
                                setIfField("origin_port", f.origin_port);
                                setIfField("destination_port", f.destination_port);
                                setIfField("origin_country", f.origin_country);
                                setIfField("destination_country", f.destination_country);
                                setIfField("currency", f.currency);
                                setIfField("order_amount", f.order_amount);
                                if (!frm.doc.case_title && (f.contract_no || f.partner_name)) {
                                    setIfField("case_title", `${f.trade_type || "Import"} — ${f.partner_name || f.contract_no}`);
                                }
                                const notes = [];
                                if (f.contract_no) notes.push(`Contract: ${f.contract_no}`);
                                if (f.payment_terms) notes.push(`Payment: ${f.payment_terms}`);

                                const applyRemaining = () => {
                                    if (window.LogisticsAIModalManager) {
                                        window.LogisticsAIModalManager.clearSession(sessionKey);
                                    }
                                    d.hide();
                                    if (notes.length) {
                                        frappe.msgprint({
                                            title: __("Thông tin bổ sung từ hợp đồng"),
                                            indicator: "blue",
                                            message: frappe.utils.escape_html(notes.join(" | "))
                                        });
                                    }
                                    frappe.show_alert({
                                        message: __("Đã điền sẵn thông tin từ hợp đồng (độ tin cậy {0}%). Vui lòng kiểm tra trước khi Lưu.", [Math.round((f.confidence || 0.8) * 100)]),
                                        indicator: "green"
                                    });
                                };

                                if (f.partner_name) {
                                    const targetDoctype = f.trade_type === "Export" ? "Customer" : "Supplier";
                                    const targetField = f.trade_type === "Export" ? "customer" : "supplier";
                                    frappe.db.exists(targetDoctype, f.partner_name).then((exists) => {
                                        if (exists) {
                                            frm.set_value(targetField, f.partner_name);
                                        } else {
                                            notes.push(`Partner (${targetDoctype} chưa tạo): ${f.partner_name}`);
                                            frappe.show_alert({
                                                message: __("{0} '{1}' chưa có trong danh mục — đã ghi vào Ghi chú để bạn tạo/chọn lại.", [targetDoctype, f.partner_name]),
                                                indicator: "orange"
                                            });
                                        }
                                        applyRemaining();
                                    });
                                } else {
                                    applyRemaining();
                                }
                            }
                        });
                    }
                });
                if (typeof d.get_close_btn === "function") d.get_close_btn().show();
                return d;
            };
            if (window.LogisticsAIModalManager) {
                window.LogisticsAIModalManager.keepDialogSession(sessionKey, () => openDlg());
            } else {
                openDlg().show();
            }
        }, __("AI & Điều hành"));

        if (!frm.is_new() && frm.doc.name) {
            frm.add_custom_button(__("Mở Trade Case Overview"), () => {
                frappe.route_options = { case_id: frm.doc.name, tab: "overview" };
                frappe.set_route("trade-case-overview");
            }, __("AI & Điều hành"));
        }
    }
});
