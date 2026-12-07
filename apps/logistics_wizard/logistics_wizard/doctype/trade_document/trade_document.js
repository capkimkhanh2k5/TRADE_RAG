// Copyright (c) 2026, Logistics Wizard and contributors
// For license information, please see license.txt

frappe.ui.form.on("Trade Document", {
    refresh(frm) {
        if (!frm.is_new()) {
            const ccStatus = frm.doc.cross_check_status || "Pending";
            const ccSummary = frm.doc.cross_check_summary || "";
            frm.dashboard.clear_headline();
            if (ccStatus === "Mismatch") {
                frm.dashboard.set_headline(__("Cảnh báo đối chiếu chéo 3 bên: {0}", [ccSummary]), "red");
            } else if (ccStatus === "Matched") {
                frm.dashboard.set_headline(__("Đối chiếu chéo 3 bên: {0}", [ccSummary || "Khớp 100%"]), "green");
            } else if (ccStatus === "Insufficient Data") {
                frm.dashboard.set_headline(__("Đối chiếu chéo 3 bên (Chưa đủ dữ liệu): {0}", [ccSummary || "Cần OCR ít nhất 2 chứng từ."]), "orange");
            } else {
                frm.dashboard.set_headline(__("Đối chiếu chéo 3 bên: Chưa kiểm tra (Pending)"), "blue");
            }

            if (frm.doc.file_url) {
                frm.add_custom_button(__("Xem tài liệu"), () => {
                    const url = String(frm.doc.file_url || "").trim();
                    if (!url.startsWith("/files/") && !url.startsWith("/private/files/")) {
                        frappe.msgprint(__("Đường dẫn tài liệu không hợp lệ."));
                        return;
                    }
                    const safeUrl = frappe.utils.escape_html(encodeURI(url));
                    const isImage = /\.(png|jpe?g|gif|webp|svg)(\?.*)?$/i.test(url);
                    const body = isImage
                        ? `<div style="text-align:center;"><img src="${safeUrl}" style="max-width:100%;max-height:70vh;border:1px solid #e5e7eb;border-radius:6px;" /></div>`
                        : `<iframe src="${safeUrl}" style="width:100%;height:70vh;border:1px solid #e5e7eb;border-radius:6px;"></iframe>`;
                    const d = new frappe.ui.Dialog({
                        title: __("Xem chứng từ: {0}", [frm.doc.document_name || frm.doc.name]),
                        size: "large",
                        fields: [{ fieldtype: "HTML", fieldname: "preview_html", options: `${body}<div style="margin-top:8px;text-align:right;"><a href="${safeUrl}" target="_blank" rel="noopener noreferrer" class="btn btn-xs btn-default">Mở tab mới / Tải về &rarr;</a></div>` }],
                    });
                    d.show();
                });
            }

            frm.add_custom_button(__("Trích xuất OCR (AI)"), () => {
                if (frm.doc.file_url) {
                    frappe.call({
                        method: "logistics_wizard.document_engine.ocr_and_crosscheck.extract_trade_document_ocr",
                        args: { doc_name: frm.doc.name },
                        freeze: true,
                        freeze_message: __("AI đang bóc tách dữ liệu chứng từ..."),
                        callback(r) {
                            const res = r && r.message;
                            if (res && res.ok) {
                                frappe.show_alert({ message: __("Đã trích xuất OCR thành công."), indicator: "green" });
                                frm.reload_doc();
                            } else {
                                frappe.msgprint({
                                    title: __("Lỗi trích xuất OCR"),
                                    indicator: "red",
                                    message: (res && res.error) || __("Không thể trích xuất file.")
                                });
                            }
                        }
                    });
                } else {
                    const d = new frappe.ui.Dialog({
                        title: __("Trích xuất OCR từ nội dung chứng từ"),
                        fields: [{ fieldname: "raw_text", fieldtype: "Small Text", label: __("Dán nội dung chứng từ"), reqd: 1 }],
                        primary_action_label: __("Trích xuất"),
                        primary_action(vals) {
                            frappe.call({
                                method: "logistics_wizard.document_engine.ocr_and_crosscheck.extract_trade_document_ocr",
                                args: { doc_name: frm.doc.name, raw_text: vals.raw_text },
                                freeze: true,
                                callback(r) {
                                    d.hide();
                                    const res = r && r.message;
                                    if (res && res.ok) {
                                        frappe.show_alert({ message: __("Đã trích xuất OCR thành công."), indicator: "green" });
                                        frm.reload_doc();
                                    } else {
                                        frappe.msgprint({ title: __("Lỗi"), indicator: "red", message: (res && res.error) || __("Thất bại.") });
                                    }
                                }
                            });
                        }
                    });
                    d.show();
                }
            }, __("AI & Đối chiếu"));

            if (frm.doc.trade_case) {
                frm.add_custom_button(__("Đối chiếu chéo 3 bên"), () => {
                    frappe.call({
                        method: "logistics_wizard.document_engine.ocr_and_crosscheck.cross_check_trade_case_documents",
                        args: { case_id: frm.doc.trade_case },
                        freeze: true,
                        freeze_message: __("Đang đối chiếu PO vs Invoice vs PL vs B/L..."),
                        callback(r) {
                            const res = r && r.message;
                            if (!res) return;
                            const ind = res.status === "Matched" ? "green" : (res.status === "Mismatch" ? "red" : "orange");
                            frappe.msgprint({
                                title: __("Kết quả đối chiếu chéo: {0}", [res.status]),
                                indicator: ind,
                                message: frappe.utils.escape_html(res.summary || "")
                            });
                            frm.reload_doc();
                        }
                    });
                }, __("AI & Đối chiếu"));
            }
        }
    }
});
