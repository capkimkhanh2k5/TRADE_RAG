frappe.ui.form.on('Trade Case', {
    async refresh(frm) {
        if (frm.is_new()) return;
        const name=frm.doc.name;
        frm._critical_transition_check=(frm._critical_transition_check||0)+1;
        const ticket=frm._critical_transition_check;
        try {
            const result=await frappe.xcall('logistics_wizard.stage_gate.get_case_transition_status',{case_id:name});
            if (frm.doc.name!==name || ticket!==frm._critical_transition_check) return;
            frm.set_df_property('current_stage','read_only',Boolean(result.blocked));
            if (result.blocked) frm.set_intro(frappe.utils.escape_html(result.reason),'red');
            else frm.set_intro('');
        } catch (error) {
            if (frm.doc.name!==name || ticket!==frm._critical_transition_check) return;
            frm.set_df_property('current_stage','read_only',1);
            frm.set_intro('Chưa xác minh được điều kiện chuyển chặng. Làm mới để thử lại.','orange');
        }
    }
});
