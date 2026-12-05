// Native form/layout retained; authoritative totals, status and allocation come from the server.
(function(){
    const API='logistics_wizard.costing_engine.api.';
    function showAudit(result){
        const esc=value=>frappe.utils.escape_html(String(value==null?'':value));
        if(!result || typeof result!=='object'){frappe.msgprint('Chưa xác minh được kết quả kiểm toán. Hãy thử làm mới.');return;}
        const errors=result.errors||[],warnings=result.warnings||[],anomalies=result.anomalies||[];
        const list=(title,items)=>items.length?'<h5>'+title+'</h5><ul>'+items.map(item=>'<li>'+esc(typeof item==='object'?[item.severity,item.details||item.message||item.description||item.rule||item.type].filter(Boolean).join(' — ') : item)+'</li>').join('')+'</ul>':'';
        const failed=result.passed===false||errors.length>0;
        frappe.msgprint({title:'Kiểm toán chi phí',indicator:failed?'red':warnings.length?'orange':'green',
            message:'<p><strong>'+(failed?'Cần xử lý trước khi hoàn tất':warnings.length?'Có cảnh báo cần rà soát':'Đã đạt kiểm tra chi phí')+'</strong></p>'+list('Lỗi cần xử lý',errors)+list('Cảnh báo',warnings)+
                (anomalies.length?'<details><summary>Chi tiết phát hiện ('+anomalies.length+')</summary>'+list('Phát hiện',anomalies)+'</details>':'')});
    }
    const saved=frm=>{if(frm.is_new()||frm.is_dirty()){frappe.msgprint('Lưu Trade Cost Sheet trước khi kiểm tra/phân bổ.');return false;}return true;};
    async function preview(frm){
        if(!saved(frm))return;
        let factors;
        if(frm.doc.allocation_rule==='Custom Factor')factors=await new Promise(resolve=>frappe.prompt([{fieldname:'factors',fieldtype:'Code',options:'JSON',label:'JSON row_id nguồn -> hệ số',reqd:1,default:'{}'}],v=>resolve(v.factors),'Hệ số phân bổ tùy chỉnh'));
        await frappe.require('cost_operations.bundle.js');
        try{
            const result=await window.LogisticsCostUI.request('preview_allocation',{cost_sheet_name:frm.doc.name,rule:frm.doc.allocation_rule,custom_weights:factors});
            frm._m4Preview={...result,factors,sheet:frm.doc.name};
            window.LogisticsCostUI.showPreview(result);
        }catch(error){frm._m4Preview=null;frappe.msgprint(frappe.utils.escape_html(error.message));}
    }
    frappe.ui.form.on('Trade Cost Sheet',{
        setup(frm){['total_estimated_cost','total_actual_cost','variance_amount','variance_pct','actual_landed_cost','invoices_total','invoices_received','costs_verified','costs_allocated','cost_finalization_status'].forEach(f=>frm.set_df_property(f,'read_only',1));},
        refresh(frm){
            frm.toggle_display('section_export_profitability',frm.doc.trade_type==='Export');frm._m4Preview=null;
            if(frm.is_new())return;
            frm.add_custom_button('AI phân tích chi phí',()=>{if(saved(frm))window.LogisticsBusinessAI.open('cost',frm.doc.trade_case,frm.doc.name);},'Thao tác');
            frm.add_custom_button('Kiểm toán',()=>{if(saved(frm))frappe.call({method:API+'audit_case_costs',args:{case_id:frm.doc.trade_case},callback:r=>showAudit(r.message)});},'Thao tác');
            if(frm.doc.trade_type==='Import'){
                frm.add_custom_button('Xem trước phân bổ',()=>preview(frm),'Thao tác');
                frm.add_custom_button('Phân bổ & tạo LCV',async()=>{
                    if(!saved(frm)||frm._m4Busy)return;
                    const p=frm._m4Preview;
                    if(!p||p.sheet!==frm.doc.name){frappe.msgprint('Chạy Xem trước phân bổ trước khi tạo LCV bản nháp.');return;}
                    frm._m4Busy=true;
                    try{
                        const r=await window.LogisticsCostUI.request('allocate_and_sync_lcv',{cost_sheet_name:frm.doc.name,auto_submit:0,rule:p.rule,preview_token:p.preview_token,custom_weights:p.factors},true);
                        frappe.msgprint(frappe.utils.escape_html(r.lcv_name)+' — '+(r.lcv_docstatus===1?'Đã duyệt và xác minh':'Bản nháp; chưa ghi sổ giá vốn. Hãy duyệt trên biểu mẫu ERPNext.'));
                    }catch(error){frappe.msgprint(frappe.utils.escape_html(error.message));}
                    finally{frm._m4Busy=false;frm._m4Preview=null;frm.reload_doc();}
                },'Thao tác');
            }
            if(frm.doc.landed_cost_voucher)frm.add_custom_button('Mở Landed Cost Voucher',()=>frappe.set_route('Form','Landed Cost Voucher',frm.doc.landed_cost_voucher),'Thao tác');
        }
    });
    frappe.ui.form.on('Trade Cost Document Link',{
        document_type(frm,cdt,cdn){const row=locals[cdt][cdn];frappe.model.set_value(cdt,cdn,'party_type',['Purchase Receipt','Purchase Invoice'].includes(row.document_type)?'Supplier':['Sales Order','Delivery Note','Sales Invoice'].includes(row.document_type)?'Customer':'');}
    });
})();
