// Automatically loaded by Frappe for this DocType; no schema or global hook change.
frappe.ui.form.on('Trade Warehouse Receipt', {
    setup(frm) {
        ['purchase_receipt', 'received_qty', 'damaged_qty', 'missing_qty', 'discrepancy_alert',
            'discrepancy_details', 'inspected_by', 'inspected_at', 'receiving_status'].forEach(field => {
            frm.set_df_property(field, 'read_only', 1);
        });
        frm.set_df_property('purchase_receipt', 'hidden', 1);
    },
    refresh(frm) {
        return new Promise(resolve => {
            const timer = setTimeout(() => {
                frappe.msgprint({title: 'Không tải được giao diện kho', message: 'Hãy làm mới trang. Chưa thực hiện thao tác ghi dữ liệu.', indicator: 'red'});
                resolve();
            }, 20000);
            frappe.require('warehouse_receiving.bundle.js').then(() => {
                clearTimeout(timer);
                if (window.LogisticsWarehouseUI) resolve(window.LogisticsWarehouseUI.refresh(frm));
                else { frappe.msgprint('Không tải được module giao diện kho.'); resolve(); }
            }).catch(() => { clearTimeout(timer); frappe.msgprint('Không tải được module giao diện kho.'); resolve(); });
        });
    }
});
