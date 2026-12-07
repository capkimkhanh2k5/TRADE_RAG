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
    const select=(c,s)=>c && c.$el?c.$el(s):root.jQuery(s);
    function bind(controller){
        const $=s=>select(controller,s);
        $('.tcd-alloc-btn').off('click.m4Ops').on('click.m4Ops',function(e){
            e.stopPropagation();controller.currentRule=root.jQuery(this).data('rule');
            $('.tcd-alloc-btn').removeClass('active');root.jQuery(this).addClass('active');allocation(controller);
        });
        $('#tcd-btn-apply-lcv').off('click.m4Ops').on('click.m4Ops',e=>{e.stopPropagation();apply(controller);});
        $('#tcd-case-selector').off('change.m4Ops').on('change.m4Ops',function(e){e.stopPropagation();controller._m4Factors=null;controller.load_data(root.jQuery(this).val());});
    }
    function table(p){
        const n='style="text-align:right;white-space:nowrap"',code='style="white-space:nowrap"';
        return p.allocated_items.map(r=>`<tr><td ${code}>${esc(r.item_code)}${r.item_name&&r.item_name!==r.item_code?'<br><small>'+esc(r.item_name)+'</small>':''}</td>
            <td ${code}>${esc(r.receipt_document_type||'')} ${esc(r.receipt_document)}<details><summary>Định danh dòng nguồn</summary><small>${esc(r.row_id)}<br>PO Item: ${esc(r.purchase_order_item||'—')}</small></details></td>
            <td ${n}>${esc(r.qty)} ${esc(r.uom)}</td><td ${n}>${esc(money(r.base_amount/r.qty,p.base_currency,p.precision))}</td>
            <td ${n}>${esc(money(r.allocated_charges,p.base_currency,p.precision))}</td><td ${n}>${esc(money(r.new_valuation_rate,p.base_currency,p.precision))}</td><td ${n}>${r.base_amount>0?(100*r.allocated_charges/r.base_amount).toFixed(2)+'%':'—'}</td></tr>`).join('');
    }
    function showPreview(p){
        const dialog=new frappe.ui.Dialog({title:'Preview phân bổ ('+p.base_currency+')',size:'extra-large',fields:[{fieldname:'preview',fieldtype:'HTML'}]});
        dialog.fields_dict.preview.$wrapper.html('<div style="max-width:100%;overflow-x:auto"><table class="table table-bordered" style="min-width:1000px;width:100%;margin-bottom:0"><thead><tr>'+['Mã hàng','Chứng từ nguồn / truy vết','Số lượng','Đơn giá gốc','Chi phí phân bổ','Đơn giá sau phân bổ','Tỷ lệ'].map((h,i)=>'<th style="white-space:nowrap;text-align:'+(i>1?'right':'left')+'">'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+table(p)+'</tbody></table></div>');
        dialog.$wrapper.find('.modal-dialog').css({width:'96vw','max-width':'1200px'});dialog.show();return dialog;
    }
    async function allocation(controller){
        const $=s=>select(controller,s);
        const ticket=controller._m4Ticket=(controller._m4Ticket||0)+1;
        controller._m4Preview=null;
        $('#tcd-allocation-status').text('Đang kiểm tra điều kiện phân bổ…');
        $('#tcd-btn-apply-lcv').text('Tạo / cập nhật LCV Draft').prop('disabled',true).show();
        const c=controller.liveData;
        if(controller._m4RuleData!==c){
            controller._m4RuleData=c;controller._m4Factors=null;
            controller.currentRule=Object.keys(rules).find(key=>rules[key]===(c||{}).allocation_rule)||null;
        }
        if(!c || !c.success || c.trade_type!=='Import' || !c.cost_sheet_name){
            const message=c && c.trade_type==='Export'?'Không áp dụng Landed Cost nhập kho cho Export. Xem hiệu quả xuất khẩu.':'Cần lưu Cost Sheet và liên kết chứng từ nhập kho đã duyệt trước khi phân bổ.';
            $('#tcd-allocation-tbody').html('<tr><td colspan="7">'+esc(message)+'</td></tr>');
            $('#tcd-allocation-status').text(message);
            if(c && c.trade_type==='Export'){$('#tcd-btn-apply-lcv').hide();$('.tcd-alloc-btn').hide();}
            return;
        }
        $('.tcd-alloc-btn').show();
        if(c.lcv_docstatus===1)$('#tcd-btn-apply-lcv').hide();
        if(!$('.tcd-alloc-btn[data-rule="custom"]').length){$('.tcd-alloc-btn').last().after('<button class="tcd-alloc-btn" data-rule="custom">Custom Factor</button>');}
        bind(controller);
        $('.tcd-alloc-btn').removeClass('active');
        if(!rules[controller.currentRule]){
            $('#tcd-allocation-tbody').html('<tr><td colspan="7">Chọn phương pháp phân bổ để xem preview.</td></tr>');
            $('#tcd-allocation-status').text('Chưa chọn phương pháp phân bổ.');return;
        }
        $('.tcd-alloc-btn[data-rule="'+controller.currentRule+'"]').addClass('active');
        if(!Array.isArray(c.items_to_allocate) || c.items_to_allocate.length===0){
            const emptyMsg='Chưa có Purchase Receipt đã Submit hoặc Purchase Invoice cập nhật kho để phân bổ LCV.';
            $('#tcd-allocation-tbody').html('<tr><td colspan="7" class="text-muted">'+esc(emptyMsg)+'</td></tr>');
            $('#tcd-allocation-status').text(emptyMsg);
            return;
        }
        if(controller.currentRule==='custom' && !controller._m4Factors){
            $('#tcd-allocation-status').text('Cần nhập hệ số phân bổ trước khi tạo LCV Draft.');
            const keys=(c.items_to_allocate||[]).map(r=>r.row_id).join('\n');
            frappe.prompt([{fieldname:'factors',fieldtype:'Code',label:'JSON: source row_id → factor',options:'JSON',reqd:1,default:'{}',description:esc(keys)}],v=>{
                try{controller._m4Factors=JSON.parse(v.factors);allocation(controller);}catch(_){frappe.msgprint('JSON hệ số không hợp lệ.');}
            },'Nhập hệ số phân bổ tường minh');return;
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
        if(!p || !controller.liveData || p.sheet!==controller.liveData.cost_sheet_name){frappe.msgprint('Preview hợp lệ trước khi tạo LCV Draft.');return;}
        if(controller.liveData.trade_type!=='Import' || controller.liveData.lcv_docstatus===1)return;
        const data=controller.liveData;
        controller._m4Busy=true;
        $('#tcd-btn-apply-lcv').text('Đang tạo / cập nhật LCV…').prop('disabled',true);
        $('#tcd-allocation-status').text('Đang gửi phân bổ. Vui lòng chờ kết quả xác nhận.');
        try{
            const r=await request('allocate_and_sync_lcv',{cost_sheet_name:p.sheet,auto_submit:0,rule:p.rule,preview_token:p.preview_token,
                custom_weights:p.rule==='Custom Factor'?JSON.stringify(controller._m4Factors):undefined},true);
            if(!r.success)throw new Error(r.error||'Máy chủ chưa xác nhận LCV.');
            if(controller.liveData===data)frappe.msgprint({title:'Landed Cost Voucher',message:esc(r.lcv_name)+' — '+(r.lcv_docstatus===1?'Submitted đã xác minh':'Draft; chưa vốn hóa. Submit qua form ERPNext chuẩn.')});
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
        const curr=c.currency||'USD';
        for(const [id,value] of [['po',c.po_value],['est',c.estimated_cost],['act',c.actual_cost]])$('#tcd-kpi-'+id+'-val').text(money(value,curr));
        $('#tcd-kpi-var-val').text(money(c.variance_amount,curr)+' ('+c.variance_pct+'%)');
        $('#tcd-variance-caption').text(Number(c.variance_amount)>0?'Chi phí thực tế vượt dự toán':Number(c.variance_amount)<0?'Chi phí thực tế thấp hơn dự toán':'Chi phí thực tế bằng dự toán');
        $('#tcd-lcv-badge').text(c.trade_type==='Export'?'Không áp dụng':(c.lcv_id||'Chưa liên kết')+' / '+(c.lcv_docstatus===1?'Submitted':c.lcv_docstatus===2?'Cancelled':c.lcv_docstatus===0?'Draft':'Chưa xác minh'));
        $('#tcd-lcv-badge').off('click.m4').on('click.m4',()=>{if(c.lcv_id)frappe.set_route('Form','Landed Cost Voucher',c.lcv_id);});
        $('#tcd-lcv-card').toggle(c.trade_type==='Import');
        $('a[href="/app/landed-cost-voucher"]').off('click.m4').on('click.m4',e=>{e.preventDefault();frappe.set_route(c.lcv_id?'Form':'List','Landed Cost Voucher',c.lcv_id);});
        if(c.trade_type==='Export'){
            const p=c.export_profitability||{};
            const rows=[['Doanh thu xuất khẩu',p.export_revenue],['Giá vốn (COGS)',p.export_cogs],['Chi phí logistics',p.export_logistics_cost],['Lợi nhuận thực tế',p.export_net_profit]];
            $('#tcd-export-profitability-box').html('<div class="m4-profit-header"><strong>Hiệu Quả Lô Xuất Khẩu (Export Margin)</strong>'+ (p.evidence_complete?'<span class="'+(p.export_net_margin_pct<0?'delay-tag-positive':'delay-tag-ontime')+'">'+esc(p.export_net_margin_pct)+'% Biên lợi nhuận</span>':'')+'</div>'+
                (p.evidence_complete?'<table class="table tc-table">'+rows.map(([label,value],i)=>'<tr'+(i===3?' class="m4-profit-total"':'')+'><td>'+esc(label)+'</td><td class="text-right">'+esc(money(value,curr,c.summary?.precision??2))+'</td></tr>').join('')+'</table>':
                '<p class="text-warning">'+esc(p.evidence_message||'Chưa đủ chứng từ thực tế để xác minh lợi nhuận.')+'</p>')).show();
        }else $('#tcd-export-profitability-box').hide().empty();
    }
    function empty(controller,message='Không có dữ liệu M4 đã xác minh. Hãy làm mới.'){
        const $=s=>select(controller,s);
        $('#tcd-status-badge').text('UNVERIFIED');$('#tcd-lcv-badge').text('—');
        $('#tcd-audit-badge').text('—');$('#tcd-audit-list').text(message);$('#tcd-variance-caption').text(message);
        $('#tcd-kpi-po-val,#tcd-kpi-est-val,#tcd-kpi-act-val,#tcd-kpi-var-val').text('—');
        $('#tcd-cost-items-tbody,#tcd-allocation-tbody').html('<tr><td colspan="7">'+esc(message)+'</td></tr>');
        $('#tcd-allocation-status').text(message);
        $('#tcd-btn-apply-lcv').prop('disabled',true);
        $('#tcd-export-profitability-box').hide().empty();$('#tcd-lcv-card').hide();
    }
    root.LogisticsCostUI={request,allocation,apply,decorate,empty,table,showPreview};
})(window,frappe);
