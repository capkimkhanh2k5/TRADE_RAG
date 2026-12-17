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
            frm.add_custom_button('AI bóc tách hóa đơn chi phí',()=>{
                const sessionKey='tcs_invoice_parse:'+frm.doc.name;
                const mgr=window.LogisticsAIModalManager;
                const createDlg=({resetSession}={})=>{
                    const d=new frappe.ui.Dialog({
                        title:'AI Bóc tách Hóa đơn Chi phí (Bản nháp)',
                        size:'large',
                        static:true,
                        fields:[
                            {fieldname:'invoice_text',fieldtype:'Small Text',label:'Dán nội dung hóa đơn / Debit Note',reqd:1},
                            {fieldname:'preview_area',fieldtype:'HTML'}
                        ],
                        primary_action_label:'Bóc tách dòng chi phí',
                        primary_action(vals){
                            const $preview=d.fields_dict.preview_area.$wrapper;
                            $preview.html('<div class="text-muted" style="padding:8px 0;"><i class="fa fa-spinner fa-spin"></i> Đang bóc tách hóa đơn bằng AI...</div>');
                            frappe.call({
                                method:API+'parse_cost_invoice_ai',
                                args:{invoice_text:vals.invoice_text,cost_sheet_name:frm.doc.name,default_currency:frm.doc.currency||'USD'},
                                callback(r){
                                    const res=r&&r.message;
                                    const notifyLabel='Bóc tách hóa đơn '+frm.doc.name;
                                    if(!res||!res.ok||!(res.items||[]).length){
                                        $preview.html('<div class="alert alert-danger" style="margin-top:8px;">'+frappe.utils.escape_html((res&&res.error)||'Không bóc tách được dòng chi phí.')+'</div>');
                                        if(mgr && mgr.notifyReady && (!d.$wrapper || !d.$wrapper.is(':visible'))){
                                            mgr.notifyReady(sessionKey, notifyLabel, {isError:true, indicator:'red'});
                                        }
                                        return;
                                    }
                                    const esc=v=>frappe.utils.escape_html(String(v==null?'':v));
                                    const isVat=it=>String(it.cost_type||'').toLowerCase()==='tax' && /\b(vat|gtgt|value\s*added)\b|giá\s*trị\s*gia\s*tăng/i.test((it.cost_description||'')+' '+(it.remarks||''));
                                    const rowsHtml=res.items.map((it,idx)=>{
                                        const vat=isVat(it);
                                        const badge=vat?' <span style="display:inline-block;padding:1px 6px;border-radius:8px;font-size:10.5px;color:#92400e;background:#fffbeb;border:1px solid #fde68a;">VAT 1331 · Không tính LCV</span>':'';
                                        return `<tr${vat?' style="background:#fffbeb;"':''}><td style="text-align:center;"><input type="checkbox" class="tcs-ai-row-chk" data-idx="${idx}" ${vat?'':'checked'}></td><td>${esc(it.cost_type)}</td><td>${esc(it.cost_description)}${badge}</td><td>${esc(it.service_provider)}</td><td>${esc(it.invoice_number)}</td><td style="text-align:right;">${esc(it.actual_cost)} ${esc(it.currency)}</td></tr>`;
                                    }).join('');
                                    $preview.html(
                                        `<p style="color:#0f766e;margin-top:8px;"><b>Lưu ý VAS 02:</b> Các dòng thuế GTGT (VAT 1331) đã được tự động bỏ chọn để tránh cộng nhầm vào giá vốn LCV. Kiểm tra kỹ và bấm Lưu biểu mẫu sau khi chèn.</p>`+
                                        `<table class="table table-bordered table-condensed"><thead><tr><th style="width:36px;text-align:center;">Chọn</th><th>Loại chi phí</th><th>Mô tả</th><th>Nhà cung cấp</th><th>Số HĐ</th><th>Thực tế</th></tr></thead><tbody>${rowsHtml}</tbody></table>`+
                                        `<div style="display:flex;justify-content:flex-end;gap:8px;margin-top:8px;">`+
                                            `<button type="button" class="btn btn-xs btn-default tcs-ai-reset-btn"><i class="fa fa-refresh"></i> Làm mới</button>`+
                                            `<button type="button" class="btn btn-xs btn-primary tcs-ai-insert-btn">Chèn bản nháp vào bảng (Chưa lưu)</button>`+
                                        `</div>`
                                    );
                                    $preview.find('.tcs-ai-reset-btn').off('click').on('click',()=>{if(resetSession)resetSession();});
                                    $preview.find('.tcs-ai-insert-btn').off('click').on('click',function(){
                                        let added=0;
                                        $preview.find('.tcs-ai-row-chk:checked').each(function(){
                                            const it=res.items[Number($(this).attr('data-idx'))];
                                            if(!it)return;
                                            const row=frm.add_child('cost_items');
                                            row.cost_type=it.cost_type;row.cost_description=it.cost_description;row.service_provider=it.service_provider;row.invoice_number=it.invoice_number;row.invoice_date=it.invoice_date||undefined;row.currency=it.currency;row.actual_cost=it.actual_cost;row.remarks=it.remarks;
                                            added+=1;
                                        });
                                        if(!added){frappe.msgprint('Vui lòng chọn ít nhất 1 dòng chi phí.');return;}
                                        frm.refresh_field('cost_items');
                                        if(mgr)mgr.clearSession(sessionKey);
                                        d.hide();
                                        frappe.show_alert({message:`Đã thêm ${added} dòng chi phí bản nháp. Vui lòng kiểm tra và Lưu.`,indicator:'blue'});
                                    });
                                    if(mgr && mgr.notifyReady && (!d.$wrapper || !d.$wrapper.is(':visible'))){
                                        mgr.notifyReady(sessionKey, notifyLabel);
                                    }
                                }
                            });
                        }
                    });
                    if(typeof d.get_close_btn==='function')d.get_close_btn().show();
                    return d;
                };
                if(mgr)mgr.keepDialogSession(sessionKey,createDlg);
                else createDlg().show();
            },'Thao tác');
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
