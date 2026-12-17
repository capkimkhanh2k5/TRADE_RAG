/* M4 presentation: allocation is computed only by the server used to create LCV. */
(function(root,frappe){
    'use strict';
    const API='logistics_wizard.costing_engine.api.';
    const esc=v=>frappe.utils.escape_html(String(v==null?'':v));
    const money=(v,c,p=2)=>{try{return new Intl.NumberFormat(undefined,{style:'currency',currency:c,minimumFractionDigits:p,maximumFractionDigits:p}).format(Number(v));}catch(_){return String(v)+' '+c;}};
    const errorMessage=x=>{
        const text=String(x && (x.responseJSON||x).exception || 'Yêu cầu M4 bị từ chối hoặc mất kết nối. Làm mới trước khi thử lại.').replace(/^[\w.]+(?:Error|Exception):\s*/,'');
        if(text.startsWith('Missing positive weight allocation data'))return 'Chưa có trọng lượng hợp lệ. Bổ sung dữ liệu nguồn hoặc chọn phương pháp phân bổ khác.';
        if(text.startsWith('Missing positive volume allocation data'))return 'Chưa có thể tích hợp lệ. Bổ sung dữ liệu nguồn hoặc chọn phương pháp phân bổ khác.';
        return text;
    };
    const request=(method,args,write=false)=>new Promise((resolve,reject)=>frappe.call({method:API+method,args,type:write?'POST':'GET',freeze:write,silent:!write,
        callback:r=>r && r.message && !r.exc ? resolve(r.message) : reject(new Error('Không xác minh được phản hồi M4.')),
        error:x=>reject(new Error(errorMessage(x)))}));
    const rules={value:'By Value',qty:'By Quantity',weight:'By Weight',volume:'By Volume',custom:'Custom Factor'};
    const ruleLabels={value:'Theo trị giá',qty:'Theo số lượng',weight:'Theo trọng lượng',volume:'Theo thể tích CBM',custom:'Hệ số tùy chỉnh'};
    const select=(c,s)=>c && c.wrapper?root.jQuery(c.wrapper).find(s):(c && c.$el?c.$el(s):root.jQuery(s));
    function bind(controller){
        const $=s=>select(controller,s);
        const $root=controller && controller.wrapper ? root.jQuery(controller.wrapper) : root.jQuery(document);
        $('.tcd-alloc-btn').off('click.m4Ops').on('click.m4Ops',function(e){
            e.stopPropagation();controller.currentRule=root.jQuery(this).data('rule');
            $('.tcd-alloc-btn').removeClass('active');root.jQuery(this).addClass('active');allocation(controller);
        });
        $('#tcd-btn-apply-lcv').off('click.m4Ops').on('click.m4Ops',e=>{e.stopPropagation();apply(controller);});
        $('#tcd-case-selector').off('change.m4Ops').on('change.m4Ops',function(e){e.stopPropagation();controller._m4Factors=null;controller.load_data(root.jQuery(this).val());});
        $root.off('click.m4InvoiceAi','.m4-btn-ai-parse-invoice').on('click.m4InvoiceAi','.m4-btn-ai-parse-invoice',function(e){
            e.stopPropagation();
            const btn=root.jQuery(this);
            openInvoiceParserDialog(btn.attr('data-case')||controller.currentCaseId||'', btn.attr('data-sheet')||'', btn.attr('data-currency')||'USD', controller);
        });
    }
    const isDeductibleVat=it=>{
        const ctype=String((it&&it.cost_type)||'').trim().toLowerCase();
        const desc=(String((it&&it.cost_description)||'')+' '+String((it&&it.remarks)||'')).toLowerCase();
        return ctype==='tax' && /\b(vat|gtgt|value\s*added)\b|giá\s*trị\s*gia\s*tăng/i.test(desc);
    };
    function openInvoiceParserDialog(caseId, sheetName, defaultCurrency, controller){
        const sessionKey='invoice_parse:'+(caseId||'')+':'+(sheetName||'');
        const mgr=root.LogisticsAIModalManager;
        const buildDlg=({resetSession}={})=>{
            const dialog=new frappe.ui.Dialog({
                title:'AI Bóc tách Hóa đơn / Debit Note (Xem trước)',
                size:'large',
                static:true,
                fields:[
                    {fieldname:'invoice_text',fieldtype:'Small Text',label:'Dán nội dung Debit Note / Invoice cần bóc tách',reqd:1,
                        description:'AI sẽ nhận diện các dòng phí gốc theo chuẩn VAS 02 (bỏ qua Subtotal/Total để tránh đếm trùng và tự bỏ tick VAT 1331 được khấu trừ).'},
                    {fieldname:'preview_area',fieldtype:'HTML'}
                ],
                primary_action_label:'Phân tích hóa đơn (Xem trước)',
                primary_action(values){
                    const text=String((values&&values.invoice_text)||'').trim();
                    if(!text){frappe.msgprint('Vui lòng dán nội dung hóa đơn.');return;}
                    const $wrap=dialog.fields_dict.preview_area.$wrapper;
                    $wrap.html('<div class="text-muted" style="padding:10px 0;"><i class="fa fa-spinner fa-spin"></i> Đang bóc tách hóa đơn bằng AI...</div>');
                    frappe.call({
                        method:API+'parse_cost_invoice_ai',
                        args:{invoice_text:text,cost_sheet_name:sheetName||undefined,default_currency:defaultCurrency||'USD'},
                        type:'POST',
                        callback(r){
                            const res=r&&r.message;
                            const notifyLabel='Bóc tách hóa đơn'+(sheetName?(' '+sheetName):(caseId?(' '+caseId):''));
                            if(!res||res.ok===false){
                                $wrap.html('<div class="alert alert-danger" style="margin-top:8px;">'+esc((res&&res.error)||'Không thể bóc tách hóa đơn.')+'</div>');
                                if(mgr && mgr.notifyReady && (!dialog.$wrapper || !dialog.$wrapper.is(':visible'))){
                                    mgr.notifyReady(sessionKey, notifyLabel, {isError:true, indicator:'red'});
                                }
                                return;
                            }
                            const items=res.items||[];
                            const warnings=res.warnings||[];
                            const vatCount=items.filter(isDeductibleVat).length;
                            const tableHtml=items.length
                                ? '<div style="overflow-x:auto;margin-top:8px;"><table class="table table-bordered table-sm" style="font-size:12.5px;"><thead><tr><th style="width:36px;text-align:center;"><input type="checkbox" class="m4-inv-check-all" title="Chọn tất cả"/></th><th>Loại phí</th><th>Diễn giải</th><th>Nhà cung cấp</th><th>Số HĐ</th><th>Tiền tệ</th><th style="text-align:right;">Thực chi</th><th>Độ tin cậy</th></tr></thead><tbody>'
                                    +items.map((it,idx)=>{
                                        const vat=isDeductibleVat(it);
                                        const badge=vat?' <span style="display:inline-block;padding:1px 6px;border-radius:8px;font-size:10.5px;font-weight:600;color:#92400e;background:#fffbeb;border:1px solid #fde68a;">VAT 1331 · Không tính LCV (VAS 02)</span>':'';
                                        return '<tr'+(vat?' style="background:#fffbeb;"':'')+'><td style="text-align:center;"><input type="checkbox" class="m4-inv-row-chk" data-idx="'+idx+'" '+(vat?'':'checked')+'/></td><td><strong>'+esc(it.cost_type||'Other')+'</strong></td><td>'+esc(it.cost_description||'')+badge+'</td><td>'+esc(it.service_provider||'—')+'</td><td><code>'+esc(it.invoice_number||'—')+'</code></td><td>'+esc(it.currency||defaultCurrency)+'</td><td style="text-align:right;font-weight:600;">'+esc(money(it.actual_cost||0,it.currency||defaultCurrency))+'</td><td>'+esc(it.confidence||'Medium')+'</td></tr>';
                                    }).join('')
                                    +'</tbody></table></div>'
                                : '<div class="alert alert-warning" style="margin-top:8px;">Không tìm thấy dòng chi phí hợp lệ trong nội dung đã dán.</div>';
                            const vasNote=vatCount?'<div style="margin-top:6px;padding:7px 10px;background:#fffbeb;border:1px solid #fde68a;border-radius:6px;font-size:12px;color:#92400e;"><strong>VAS 02 / TK 1331:</strong> Hệ thống đã tự động bỏ tick '+vatCount+' dòng thuế GTGT (VAT) để tránh cộng vào giá vốn phân bổ LCV.</div>':'';
                            const warnHtml=warnings.length
                                ? '<div style="margin-top:8px;padding:8px 12px;background:#fffbeb;border:1px solid #fde68a;border-radius:6px;font-size:12px;color:#92400e;"><strong>Cảnh báo kế toán &amp; đối soát:</strong><ul style="margin:4px 0 0 18px;padding:0;">'+warnings.map(w=>'<li>'+esc(w)+'</li>').join('')+'</ul></div>'
                                : '';
                            const applyBar='<div style="margin-top:10px;display:flex;justify-content:flex-end;gap:8px;flex-wrap:wrap;">'
                                +'<button type="button" class="btn btn-xs btn-default m4-inv-reset-btn"><i class="fa fa-refresh"></i> Làm mới</button>'
                                +(items.length
                                    ? ((sheetName?'<button type="button" class="btn btn-xs btn-default m4-open-sheet-btn"><i class="fa fa-external-link"></i> Mở '+esc(sheetName)+'</button>':'')
                                        +'<button type="button" class="btn btn-xs btn-primary m4-apply-parsed-items-btn"><i class="fa fa-plus-circle"></i> Thêm dòng đã chọn vào Cost Sheet (Bản nháp)</button>')
                                    : '')
                                +'</div><div id="m4-apply-invoice-msg" style="margin-top:6px;"></div>';
                            $wrap.html('<div style="padding:8px 10px;background:#f0fdfa;border:1px solid #99f6e4;border-radius:6px;color:#0f766e;font-size:12px;margin-top:8px;"><strong>Xem trước Read-Only:</strong> Kiểm tra và chọn dòng hợp lệ trước khi thêm vào Trade Cost Sheet ở trạng thái Nháp.</div>'+tableHtml+vasNote+warnHtml+applyBar);
                            $wrap.find('.m4-inv-check-all').on('change',function(){$wrap.find('.m4-inv-row-chk').prop('checked',root.jQuery(this).is(':checked'));});
                            $wrap.find('.m4-inv-reset-btn').off('click').on('click',()=>{if(resetSession)resetSession();});
                            $wrap.find('.m4-open-sheet-btn').off('click').on('click',()=>{dialog.hide();frappe.set_route('Form','Trade Cost Sheet',sheetName);});
                            $wrap.find('.m4-apply-parsed-items-btn').off('click').on('click',function(){
                                const selected=[];
                                $wrap.find('.m4-inv-row-chk:checked').each(function(){
                                    const item=items[Number(root.jQuery(this).attr('data-idx'))];
                                    if(item)selected.push(item);
                                });
                                if(!selected.length){frappe.msgprint('Hãy chọn ít nhất 1 dòng chi phí hợp lệ.');return;}
                                const applyBtn=root.jQuery(this);
                                applyBtn.prop('disabled',true);
                                frappe.call({
                                    method:API+'add_cost_items_draft_from_ai',
                                    args:{case_id:caseId||undefined,cost_sheet_name:sheetName||undefined,items:JSON.stringify(selected)},
                                    type:'POST',
                                    callback(ar){
                                        applyBtn.prop('disabled',false);
                                        const out=ar&&ar.message;
                                        if(!out||!out.ok){
                                            $wrap.find('#m4-apply-invoice-msg').html('<div class="alert alert-danger" style="padding:6px 10px;font-size:12px;">'+esc((out&&out.error)||'Không thể thêm dòng nháp vào Cost Sheet.')+'</div>');
                                            return;
                                        }
                                        $wrap.find('#m4-apply-invoice-msg').html('<div class="alert alert-success" style="padding:6px 10px;font-size:12px;">Đã thêm <strong>'+esc(out.added_count)+'</strong> dòng bản nháp vào <strong>'+esc(out.cost_sheet_name)+'</strong> (Chưa duyệt).</div>');
                                        frappe.show_alert({message:'Đã thêm '+out.added_count+' dòng nháp vào '+out.cost_sheet_name,indicator:'green'});
                                        if(controller && controller.load_data && (caseId||out.case_id))controller.load_data(caseId||out.case_id);
                                    },
                                    error(){applyBtn.prop('disabled',false);}
                                });
                            });
                            if(mgr && mgr.notifyReady && (!dialog.$wrapper || !dialog.$wrapper.is(':visible'))){
                                mgr.notifyReady(sessionKey, notifyLabel);
                            }
                        }
                    });
                }
            });
            if(typeof dialog.get_close_btn==='function')dialog.get_close_btn().show();
            return dialog;
        };
        if(mgr)return mgr.keepDialogSession(sessionKey,buildDlg);
        const dlg=buildDlg();dlg.show();return dlg;
    }
    function table(p){
        const n='style="text-align:right;white-space:nowrap"',code='style="min-width:110px"';
        return p.allocated_items.map(r=>`<tr><td ${code}><strong>${esc(r.item_code)}</strong>${r.item_name&&r.item_name!==r.item_code?'<br><small class="text-muted">'+esc(r.item_name)+'</small>':''}</td>
            <td><span>${esc(r.receipt_document)}</span><details><summary class="text-muted" style="cursor:pointer;font-size:11px">Truy vết nguồn</summary><small>${esc(r.receipt_document_type||'')} · ${esc(r.row_id)}<br>PO Item: ${esc(r.purchase_order_item||'—')}</small></details></td>
            <td ${n}>${esc(r.qty)} ${esc(r.uom)}</td><td ${n}>${esc(money(r.base_amount/r.qty,p.base_currency,p.precision))}</td>
            <td ${n} class="text-primary font-weight-bold">+${esc(money(r.allocated_charges,p.base_currency,p.precision))}</td><td ${n}><strong>${esc(money(r.new_valuation_rate,p.base_currency,p.precision))}</strong></td><td ${n}>${r.base_amount>0?'+'+(100*r.allocated_charges/r.base_amount).toFixed(2)+'%':'—'}</td></tr>`).join('');
    }
    function showPreview(p){
        const dialog=new frappe.ui.Dialog({title:'Xem trước phân bổ ('+p.base_currency+')',size:'extra-large',fields:[{fieldname:'preview',fieldtype:'HTML'}]});
        dialog.fields_dict.preview.$wrapper.html('<div style="max-width:100%;overflow-x:auto"><table class="table table-bordered" style="min-width:960px;width:100%;margin-bottom:0"><thead><tr>'+['Mã hàng','Chứng từ nguồn / truy vết','Số lượng','Đơn giá gốc','Chi phí phân bổ','Đơn giá sau phân bổ','% Tăng'].map((h,i)=>'<th style="white-space:nowrap;text-align:'+(i>1?'right':'left')+'">'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+table(p)+'</tbody></table></div>');
        dialog.$wrapper.find('.modal-dialog').css({width:'96vw','max-width':'1200px'});dialog.show();return dialog;
    }
    function renderFlow($, c, ruleKey, lcvText){
        let flow = $('#m4-allocation-flow');
        if (!flow.length) {
            const allocCard = $('#tcd-allocation-tbody').closest('.table-responsive');
            if (allocCard.length) flow = root.jQuery('<div id="m4-allocation-flow"></div>').insertBefore(allocCard);
        }
        if (!flow.length) return;
        const curr = c.currency || 'USD';
        const methodText = ruleLabels[ruleKey] || 'Chưa chọn';
        flow.html(`<div class="m4-flow-strip">
            <div class="m4-flow-step"><div class="m4-flow-step-tag">1. Chi phí thực tế</div><div class="m4-flow-step-val">${esc(money(c.actual_cost || 0, curr))}</div></div>
            <div class="m4-flow-arrow">→</div>
            <div class="m4-flow-step"><div class="m4-flow-step-tag">2. Phương pháp phân bổ</div><div class="m4-flow-step-val">${esc(methodText)}</div></div>
            <div class="m4-flow-arrow">→</div>
            <div class="m4-flow-step"><div class="m4-flow-step-tag">3. Trạng thái LCV ERPNext</div><div class="m4-flow-step-val">${esc(lcvText)}</div></div>
        </div>`);
    }
    async function allocation(controller){
        const $=s=>select(controller,s);
        const ticket=controller._m4Ticket=(controller._m4Ticket||0)+1;
        controller._m4Preview=null;
        $('#tcd-allocation-status').text('Đang kiểm tra điều kiện phân bổ…');
        $('#tcd-btn-apply-lcv').text('Tạo / cập nhật LCV nháp').prop('disabled',true).show();
        const c=controller.liveData;
        if(controller._m4RuleData!==c){
            controller._m4RuleData=c;controller._m4Factors=null;
            controller.currentRule=Object.keys(rules).find(key=>rules[key]===(c||{}).allocation_rule)||null;
        }
        if(!c || !c.success || c.trade_type!=='Import' || !c.cost_sheet_name){
            const message=c && c.trade_type==='Export'?'Không áp dụng phân bổ giá vốn nhập kho LCV cho lô xuất khẩu. Xem hiệu quả xuất khẩu ở cột bên phải.':'Cần lưu Cost Sheet và liên kết chứng từ nhập kho đã duyệt trước khi phân bổ.';
            $('#m4-allocation-flow').empty();
            $('#tcd-allocation-tbody').html('<tr><td colspan="7">'+esc(message)+'</td></tr>');
            $('#tcd-allocation-status').text(message);
            if(c && c.trade_type==='Export'){$('#tcd-btn-apply-lcv').hide();$('.tcd-alloc-btn').hide();}
            return;
        }
        $('.tcd-alloc-btn').show();
        if(c.lcv_docstatus===1)$('#tcd-btn-apply-lcv').hide();
        if(!$('.tcd-alloc-btn[data-rule="custom"]').length){$('.tcd-alloc-btn').last().after('<button class="tcd-alloc-btn" data-rule="custom">Hệ số tùy chỉnh</button>');}
        bind(controller);
        const lcvStateText = c.lcv_docstatus===1
            ? (c.stock_cost_effective ? ((c.lcv_id||'LCV')+' · Đã ghi nhận giá vốn') : ((c.lcv_id||'LCV')+' · Đã duyệt (chưa khớp chi phí)'))
            : (c.lcv_id ? c.lcv_id+' · Bản nháp (chưa ghi nhận)' : 'Chưa tạo LCV hợp lệ');
        renderFlow($, c, controller.currentRule, lcvStateText);
        $('.tcd-alloc-btn').removeClass('active');
        if(!rules[controller.currentRule]){
            $('#tcd-allocation-tbody').html('<tr><td colspan="7">Chọn phương pháp phân bổ để xem trước kết quả.</td></tr>');
            $('#tcd-allocation-status').text('Chưa chọn phương pháp phân bổ.');return;
        }
        $('.tcd-alloc-btn[data-rule="'+controller.currentRule+'"]').addClass('active');
        if(c.allocation_error && !(c.items_to_allocate && c.items_to_allocate.length)){
            const errMsg=errorMessage({responseJSON:{exception:c.allocation_error}});
            $('#tcd-allocation-tbody').html('<tr><td colspan="7" class="text-warning">'+esc(errMsg)+'</td></tr>');
            $('#tcd-allocation-status').text('Chưa đủ chứng từ phân bổ LCV: '+errMsg);
            $('#tcd-btn-apply-lcv').prop('disabled',true);
            return;
        }
        if(!Array.isArray(c.items_to_allocate) || c.items_to_allocate.length===0){
            const emptyMsg='Chưa có Purchase Receipt đã Submit hoặc Purchase Invoice cập nhật kho để phân bổ LCV.';
            $('#tcd-allocation-tbody').html('<tr><td colspan="7" class="text-muted">'+esc(emptyMsg)+'</td></tr>');
            $('#tcd-allocation-status').text(emptyMsg);
            $('#tcd-btn-apply-lcv').prop('disabled',true);
            return;
        }
        if(controller.currentRule==='custom' && !controller._m4Factors){
            $('#tcd-allocation-status').text('Cần nhập hệ số phân bổ trước khi tạo LCV nháp.');
            const keys=(c.items_to_allocate||[]).map(r=>r.row_id).join('\n');
            frappe.prompt([{fieldname:'factors',fieldtype:'Code',label:'JSON: row_id nguồn -> hệ số',options:'JSON',reqd:1,default:'{}',description:esc(keys)}],v=>{
                try{controller._m4Factors=JSON.parse(v.factors);allocation(controller);}catch(_){frappe.msgprint('JSON hệ số không hợp lệ.');}
            },'Nhập hệ số phân bổ tùy chỉnh');return;
        }
        $('#tcd-allocation-tbody').html('<tr><td colspan="7">Đang đọc chứng từ và tính phân bổ từ máy chủ…</td></tr>');
        try{
            const p=await request('preview_allocation',{cost_sheet_name:c.cost_sheet_name,rule:rules[controller.currentRule]||c.allocation_rule,
                custom_weights:controller.currentRule==='custom'?JSON.stringify(controller._m4Factors):undefined});
            if(ticket!==controller._m4Ticket || controller.liveData!==c)return;
            controller._m4Preview={...p,sheet:c.cost_sheet_name};
            $('#tcd-allocation-tbody').html(table(p));
            const delta=(p.allocated_items.reduce((sum,r)=>sum+Number(r.allocated_charges),0)-Number(p.base_actual_cost)).toFixed(p.precision);
            $('#tcd-allocation-status').text(c.lcv_docstatus===1?
                (c.stock_cost_effective?'LCV đã duyệt và khớp chi phí. Dùng Mở LCV ERPNext để xem chứng từ.':'LCV đã duyệt nhưng chưa xác minh khớp chi phí. Mở chứng từ để rà soát theo quy trình ERPNext.'):
                !p.can_allocate?'Chưa có quyền cập nhật Cost Sheet hoặc tạo LCV.':'Độ lệch phân bổ: '+money(delta,p.base_currency,p.precision));
            $('#tcd-btn-apply-lcv').prop('disabled',!p.can_allocate || controller._m4Busy || c.lcv_docstatus===1);
        }catch(error){if(ticket===controller._m4Ticket && controller.liveData===c){
            $('#tcd-allocation-tbody').html('<tr><td colspan="7" class="text-danger">'+esc(error.message)+'</td></tr>');
            $('#tcd-allocation-status').text('Chưa thể phân bổ: '+error.message);
        }}
    }
    async function apply(controller){
        const $=s=>select(controller,s);
        const p=controller._m4Preview;
        if(controller._m4Busy)return;
        if(!p || !controller.liveData || p.sheet!==controller.liveData.cost_sheet_name){frappe.msgprint('Cần xem trước phân bổ hợp lệ trước khi tạo LCV nháp.');return;}
        if(controller.liveData.trade_type!=='Import' || controller.liveData.lcv_docstatus===1)return;
        const data=controller.liveData;
        controller._m4Busy=true;
        $('#tcd-btn-apply-lcv').text('Đang tạo / cập nhật LCV…').prop('disabled',true);
        $('#tcd-allocation-status').text('Đang gửi phân bổ. Vui lòng chờ kết quả xác nhận.');
        try{
            const r=await request('allocate_and_sync_lcv',{cost_sheet_name:p.sheet,auto_submit:0,rule:p.rule,preview_token:p.preview_token,
                custom_weights:p.rule==='Custom Factor'?JSON.stringify(controller._m4Factors):undefined},true);
            if(!r.success)throw new Error(r.error||'Máy chủ chưa xác nhận LCV.');
            if(controller.liveData===data)frappe.msgprint({title:'Landed Cost Voucher',message:esc(r.lcv_name)+' — '+(r.lcv_docstatus===1?'Đã duyệt và xác minh':'Bản nháp; chưa ghi sổ giá vốn. Hãy duyệt chứng từ trên biểu mẫu ERPNext.')});
        }catch(error){if(controller.liveData===data)frappe.msgprint(esc(error.message));}
        finally{
            controller._m4Busy=false;
            if(controller.liveData===data){controller._m4Preview=null;controller.load_data(controller.currentCaseId);}
            else if(controller.liveData)allocation(controller);
        }
    }
    function decorate(controller){
        const $=s=>select(controller,s);
        bind(controller);
        const c=controller.liveData;
        if(!c || !c.success)return;
        $('.m46-cost-ai').remove();
        $('#m4-export-summary-bar').remove();
        const curr=c.currency||'USD';
        $('#tcd-kpi-po-val').siblings('.kpi-label').text(c.trade_type==='Export'?'Trị giá hợp đồng xuất khẩu':'Trị giá hàng mua');
        const allocWrap = $('#tcd-allocation-tbody').closest('table').parent().parent();
        allocWrap.toggle(c.trade_type==='Import');
        const baseCurr=c.base_currency||curr;
        for(const [id,value] of [['po',c.po_value],['est',c.estimated_cost],['act',c.actual_cost]])$('#tcd-kpi-'+id+'-val').text(money(value,curr));
        $('#tcd-kpi-cap-note').remove();
        if(c.trade_type==='Import' && c.summary && c.summary.has_received_goods){
            const s=c.summary;
            const capText=c.stock_cost_effective
                ? `Hàng đạt PR: <strong>${esc(money(s.received_goods_value||0,curr))}</strong> · Giá vốn LCV đã vốn hóa: <strong>${esc(money(s.capitalized_landed_cost||c.actual_landed_cost,curr))}</strong>${baseCurr!==curr && s.base_capitalized_landed_cost?' ('+esc(money(s.base_capitalized_landed_cost,baseCurr,0))+')':''}`
                : `Hàng đạt PR: <strong>${esc(money(s.received_goods_value||0,curr))}</strong> · Giá vốn dự kiến (chưa LCV): <strong>${esc(money(c.actual_landed_cost||0,curr))}</strong>`;
            $('#tcd-kpi-po-val').after('<div id="tcd-kpi-cap-note" style="font-size:11px;color:#0f766e;margin-top:4px;line-height:1.4">'+capText+'</div>');
        }
        $('#tcd-kpi-var-val').text(money(c.variance_amount,curr)+' ('+c.variance_pct+'%)');
        $('#tcd-variance-caption').text(Number(c.variance_amount)>0?'Chi phí thực tế vượt dự toán':Number(c.variance_amount)<0?'Chi phí thực tế thấp hơn dự toán':'Chi phí thực tế bằng dự toán');
        const lcvBadgeState = c.lcv_docstatus===1
            ? (c.stock_cost_effective ? 'Đã duyệt & ghi nhận giá vốn' : 'Đã duyệt (chưa khớp giá vốn)')
            : c.lcv_docstatus===2 ? 'Đã hủy'
            : c.lcv_docstatus===0 ? 'Bản nháp (chưa ghi nhận)'
            : 'Chưa có LCV hợp lệ';
        $('#tcd-lcv-badge').text(c.trade_type==='Export'?'Không áp dụng':(c.lcv_id||'Chưa liên kết')+' / '+lcvBadgeState);
        $('#tcd-lcv-badge').off('click.m4').on('click.m4',()=>{if(c.lcv_id)frappe.set_route('Form','Landed Cost Voucher',c.lcv_id);});
        $('#tcd-lcv-card').toggle(c.trade_type==='Import');
        $('a[href="/app/landed-cost-voucher"]').off('click.m4').on('click.m4',e=>{e.preventDefault();frappe.set_route(c.lcv_id?'Form':'List','Landed Cost Voucher',c.lcv_id);});

        const aiSparkleSvg = (root.LogisticsBusinessAI && root.LogisticsBusinessAI.AI_SPARKLE_SVG) || '<svg class="lw-ai-sparkle-icon" width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2L14.4 8.6L21 11L14.4 13.4L12 20L9.6 13.4L3 11L9.6 8.6L12 2Z"/></svg>';
        if(c.trade_type==='Import'){
            if(root.LogisticsBusinessAI){
                const allocHeader = allocWrap.find('h4').first().parent().parent();
                if(allocHeader.length){
                    const parseBtn = `<button type="button" class="btn btn-xs btn-default btn-lw-ai m4-btn-ai-parse-invoice" data-case="${esc(c.case_id||'')}" data-sheet="${esc(c.cost_sheet_name||'')}" data-currency="${esc(curr)}" title="AI bóc tách hóa đơn / Debit Note chi phí theo chuẩn VAS 02">${aiSparkleSvg}<span>AI hóa đơn</span></button>`;
                    const allocAiBtn = root.LogisticsBusinessAI.button('cost',c.case_id,c.cost_sheet_name||'','AI phân bổ',{title:'AI phân tích chi phí & đề xuất phương án phân bổ LCV'});
                    const aiCluster = `<div class="m46-cost-ai" style="display:inline-flex;align-items:center;gap:6px;flex-wrap:nowrap;flex-shrink:0;margin-left:auto;">${parseBtn}${allocAiBtn}</div>`;
                    const titleRow = allocHeader.children().first();
                    if (titleRow.length) {
                        const topBar = root.jQuery('<div class="m46-cost-ai m46-cost-ai-top" style="width:100%;display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:nowrap;"></div>');
                        titleRow.before(topBar);
                        topBar.append(titleRow).append(aiCluster);
                    } else {
                        allocHeader.append(aiCluster);
                    }
                }
            }
            $('#tcd-export-profitability-box').hide().empty();
        }else{
            const p=c.export_profitability||{};
            const rows=[['Doanh thu xuất khẩu',p.export_revenue],['Giá vốn hàng bán',p.export_cogs],['Chi phí logistics',p.export_logistics_cost],['Lợi nhuận thực tế',p.export_net_profit]];
            $('#tcd-export-profitability-box').html('<div class="m4-profit-header"><strong>Hiệu quả lô xuất khẩu</strong>'+ (p.evidence_complete?'<span class="'+(p.export_net_margin_pct<0?'delay-tag-positive':'delay-tag-ontime')+'">'+esc(p.export_net_margin_pct)+'% Biên lợi nhuận</span>':'')+'</div>'+
                (p.evidence_complete?'<table class="table tc-table">'+rows.map(([label,value],i)=>'<tr'+(i===3?' class="m4-profit-total"':'')+'><td>'+esc(label)+'</td><td class="text-right">'+esc(money(value,curr,c.summary?.precision??2))+'</td></tr>').join('')+'</table>':
                '<p class="text-warning">'+esc(p.evidence_message||'Chưa đủ chứng từ thực tế để xác minh lợi nhuận.')+'</p>')).show();
            const openSheetBtn = c.cost_sheet_name ? `<button class="btn btn-xs btn-default" id="m4-btn-open-export-sheet">Mở ${esc(c.cost_sheet_name)}</button>` : '';
            const parseBtn = `<button type="button" class="btn btn-xs btn-default btn-lw-ai m4-btn-ai-parse-invoice" data-case="${esc(c.case_id||'')}" data-sheet="${esc(c.cost_sheet_name||'')}" data-currency="${esc(curr)}" title="AI bóc tách hóa đơn / Debit Note chi phí">${aiSparkleSvg}<span>AI hóa đơn</span></button>`;
            const aiBtn = root.LogisticsBusinessAI ? root.LogisticsBusinessAI.button('cost',c.case_id,c.cost_sheet_name||'','AI chi phí',{title:'AI phân tích chi phí & biên lợi nhuận xuất khẩu'}) : '';
            allocWrap.after(`<div id="m4-export-summary-bar" class="m4-export-bar"><div><strong>Lô xuất khẩu:</strong> Không áp dụng phân bổ giá vốn nhập kho LCV. Xem hiệu quả biên lợi nhuận ở cột bên phải.</div><div class="m46-actions-right" style="flex-wrap:nowrap;">${openSheetBtn}${parseBtn}${aiBtn}</div></div>`);
            $('#m4-btn-open-export-sheet').off('click.m4').on('click.m4',()=>{if(c.cost_sheet_name)frappe.set_route('Form','Trade Cost Sheet',c.cost_sheet_name);});
        }
    }
    function empty(controller,message='Không có dữ liệu M4 đã xác minh. Hãy làm mới.'){
        const $=s=>select(controller,s);
        $('#m4-allocation-flow').empty();
        $('#m4-export-summary-bar').remove();
        $('.m46-cost-ai').remove();
        $('#tcd-status-badge').text('Chưa xác minh');$('#tcd-lcv-badge').text('—');
        $('#tcd-audit-badge').text('—');$('#tcd-audit-list').text(message);$('#tcd-variance-caption').text(message);
        $('#tcd-kpi-po-val,#tcd-kpi-est-val,#tcd-kpi-act-val,#tcd-kpi-var-val').text('—');
        $('#tcd-cost-items-tbody,#tcd-allocation-tbody').html('<tr><td colspan="7">'+esc(message)+'</td></tr>');
        $('#tcd-allocation-status').text(message);
        $('#tcd-btn-apply-lcv').prop('disabled',true);
        $('#tcd-export-profitability-box').hide().empty();$('#tcd-lcv-card').hide();
    }
    root.LogisticsCostUI={request,allocation,apply,decorate,empty,table,showPreview};
})(window,frappe);
