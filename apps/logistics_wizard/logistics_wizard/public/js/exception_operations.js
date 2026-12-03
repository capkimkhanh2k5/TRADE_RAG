(function(root,frappe){
    'use strict';
    const API='logistics_wizard.exception_engine.api.';
    const esc=v=>frappe.utils.escape_html(String(v==null?'':v));
    const request=(name,args,write=false)=>new Promise((resolve,reject)=>frappe.call({method:API+name,args,type:write?'POST':'GET',freeze:write,
        callback:r=>r && r.message && !r.exc?resolve(r.message):reject(new Error('Không xác minh được phản hồi M6.')),
        error:()=>reject(new Error('Yêu cầu M6 bị từ chối hoặc mất kết nối. Làm mới để xác minh trước khi thử lại.'))}));
    const select=(c,s)=>c.$el?c.$el(s):root.jQuery(s);
    const readDoc=(doctype,name)=>new Promise((resolve,reject)=>frappe.call({method:'frappe.client.get',args:{doctype,name},type:'GET',
        callback:r=>r && r.message && !r.exc ? resolve(r.message) : reject(new Error('Chưa đọc được thông tin hiện tại. Hãy làm mới.')),
        error:()=>reject(new Error('Không đọc được chứng từ hiện tại. Kiểm tra quyền hoặc kết nối rồi thử lại.'))}));
    const button=(name,id,label)=>`<button class="btn btn-xs btn-default" data-m6="${name}" data-id="${esc(id)}">${esc(label)}</button>`;
    function renderExceptions(summary,actions=[]){
        const evidence=summary.health?'<details><summary>Health: '+esc(summary.health.status)+' — Chi tiết đánh giá</summary><ul>'+(summary.health.reasons||[]).map(r=>'<li>'+esc(r)+'</li>').join('')+'</ul></details>':'';
        return evidence+(summary.items.map(e=>`<div class="tc-exception-item ${e.severity==='CRITICAL'?'critical':'warning'}">
            <div class="tc-exc-header"><span class="badge ${['CRITICAL','HIGH'].includes(e.severity)?'badge-danger':'badge-warning'}">${esc(e.severity)}</span> ${button('exception',e.id,e.id)}</div>
            <div class="tc-exc-title">${esc(e.title)}</div><div class="tc-exc-meta">${esc(e.owner)} (${esc(e.department)}) · ${esc(e.due_date||'Chưa đặt hạn')} · ${esc(e.status)} ${esc(e.shipment_tracking||'')}</div>
            ${(e.responsibilities||[]).length?'<div class="tc-exc-meta">Trách nhiệm: '+e.responsibilities.map(r=>esc(r.label)).join(' · ')+'</div>':''}
            ${e.can_write?'<div class="tc-m6-controls">'+(e.port_lead_assignment?button('port-lead',e.id,'Phân công khẩn cấp: Port Lead'):'')+(e.responsibilities||[]).map((r,i)=>button('warehouse-'+i,e.id,(actions.some(a=>a.shipment_exception===e.id && a.action===r.action_title)?'Xem việc: ':'Giao việc: ')+r.label)).join('')+button('assign',e.id,'Phân công / trạng thái')+button('escalate',e.id,'Escalate')+button('resolve',e.id,'Resolve / Close')+button('new-action',e.id,'Giao việc')+'</div>':''}</div>`).join('') || '<div class="text-muted">Không có sự cố đang hoạt động. Kiểm tra health/evidence trước khi kết luận an toàn.</div>');
    }
    function renderActions(actions){
        return actions.map(a=>`<div class="tc-action-item"><div class="tc-action-date">${esc(a.date||'Chưa đặt hạn')}</div><div class="tc-action-desc">${button('action',a.id,a.action)}</div>
            <div class="tc-action-dept">${esc(a.department)} · ${esc(a.owner)} · ${esc(a.status)} ${esc(a.shipment_exception||'')} ${a.can_write?button('update-action',a.id,'Cập nhật'):''}</div></div>`).join('') || '<div class="text-muted">Không có hành động đang mở.</div>';
    }
    async function load(c,caseId,ticket){
        const $=s=>select(c,s),current=()=>ticket===c._m6Ticket && c.currentCaseId===caseId;
        const refresh=()=>c.load_case(caseId);
        try{
            const [summary,actions]=await Promise.all([request('get_case_exceptions_summary',{case_id:caseId}),request('get_case_action_items',{case_id:caseId})]);
            if(!current())return;
            $('#tc-exceptions-body').html(renderExceptions(summary,actions));$('#tc-actions-body').html(renderActions(actions));
            $('#tc-exceptions-badge,#tc-open-exceptions-badge').text(`${summary.total_open} Open (${summary.overdue} Quá hạn)`);
            const write=async(name,args)=>{
                if(!current() || c._m6Busy)return;
                c._m6Busy=true;
                try{const result=await request(name,args,true);if(result.success===false)throw new Error(result.error||'Không thể lưu M6.');if(!current())return;refresh();
                    if(name==='create_action_item' && result.created===false)frappe.set_route('Form','Trade Action Item',result.name);}
                catch(e){frappe.msgprint(esc(e.message));refresh();}
                finally{c._m6Busy=false;}
            };
            const prompt=(fields,method,args,title,original)=>frappe.prompt(fields,v=>{
                if(original){
                    const changed=Object.keys(v).some(key=>String(v[key]||'')!==String(original[key]||''));
                    if(!changed)return;
                    for(const key of Object.keys(v))if(String(v[key]||'')===String(original[key]||'') && !(method==='assign_exception' && ['assigned_to','status'].includes(key)))delete v[key];
                }
                if(method==='update_action_item')for(const key of ['owner_user','due_date','notes'])if(v[key]==='')delete v[key];
                write(method,{...args,...v});
            },title,'Lưu');
            function newAction(exceptionId,responsibility){prompt([
                {fieldname:'action_title',fieldtype:'Data',label:'Nội dung xử lý',reqd:1,default:responsibility?.action_title,read_only:responsibility?1:0},
                {fieldname:'owner_user',fieldtype:'Link',options:'User',label:'Người phụ trách (User đang hoạt động)',reqd:1},
                {fieldname:'shipment_exception',fieldtype:'Link',options:'Shipment Exception',label:'Sự cố liên quan',default:exceptionId||undefined,read_only:responsibility?1:0,get_query:()=>({filters:{trade_case:caseId}})},
                {fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý',reqd:1},
                {fieldname:'priority',fieldtype:'Select',options:'Low\nMedium\nHigh\nUrgent',default:'Medium',label:'Ưu tiên'},
                {fieldname:'notes',fieldtype:'Small Text',label:'Nội dung / ghi chú'}
            ],'create_action_item',{case_id:caseId,...(responsibility?{department:'Warehouse',shipment_exception:exceptionId,action_title:responsibility.action_title}:{})},responsibility?'Giao việc: '+responsibility.label:'Giao việc thủ công');}
            $('#tc-exceptions-body,#tc-actions-body').off('click.m6').on('click.m6','[data-m6]',async function(){
                if(!current())return;
                const el=root.jQuery(this),id=el.attr('data-id'),action=el.attr('data-m6');
                if(action==='exception'||action==='action'){frappe.set_route('Form',action==='exception'?'Shipment Exception':'Trade Action Item',id);return;}
                if(action==='new-action'){newAction(id);return;}
                const incident=summary.items.find(e=>e.id===id);
                if(action.startsWith('warehouse-')){
                    const responsibility=incident?.can_write && incident.responsibilities?.[Number(action.slice(10))];
                    if(!responsibility)return;
                    const existing=actions.find(a=>a.shipment_exception===id && a.action===responsibility.action_title);
                    if(existing)frappe.set_route('Form','Trade Action Item',existing.id);
                    else newAction(id,responsibility);
                    return;
                }
                if(action==='port-lead' && !(incident?.can_write && incident.port_lead_assignment))return;
                let doc;
                if(action==='assign'||action==='port-lead'||action==='update-action'){
                    try{doc=await readDoc(action==='update-action'?'Trade Action Item':'Shipment Exception',id);}
                    catch(error){if(current())frappe.msgprint(esc(error.message));return;}
                    if(!current())return;
                }
                if(action==='assign'||action==='port-lead')prompt([
                    {fieldname:'assigned_to',fieldtype:'Link',options:'User',label:'User phụ trách',reqd:1,default:doc.assigned_to},
                    {fieldname:'status',fieldtype:'Select',options:'\nOpen\nInvestigating\nAcknowledged\nPending Vendor',label:'Trạng thái (trống: giữ escalation)',default:['Open','Investigating','Acknowledged','Pending Vendor'].includes(doc.status)?doc.status:'',description:'Hiện tại: '+esc(doc.status)},
                    {fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý',reqd:1,default:doc.due_date},{fieldname:'notes',fieldtype:'Small Text',label:'Ghi chú bổ sung'}
                ],'assign_exception',{exception_name:id},action==='port-lead'?'Phân công khẩn cấp: Port Lead':'Phân công / xử lý sự cố',{assigned_to:doc.assigned_to,status:['Open','Investigating','Acknowledged','Pending Vendor'].includes(doc.status)?doc.status:'',due_date:doc.due_date,notes:''});
                if(action==='escalate')prompt([{fieldname:'escalated_to',fieldtype:'Link',options:'User',label:'Chuyển cấp tới User'},
                    {fieldname:'reason',fieldtype:'Small Text',label:'Lý do'}],'escalate_exception',{exception_name:id},'Escalate');
                if(action==='resolve')prompt([{fieldname:'status',fieldtype:'Select',options:'Resolved\nClosed',default:'Resolved',label:'Trạng thái'},
                    {fieldname:'resolution_notes',fieldtype:'Small Text',reqd:1,label:'Kết quả xử lý'}],'resolve_exception',{exception_name:id},'Resolve / Close');
                if(action==='update-action')prompt([{fieldname:'status',fieldtype:'Select',options:'Open\nIn Progress\nCompleted\nCancelled',label:'Trạng thái',reqd:1,default:doc.status},
                    {fieldname:'owner_user',fieldtype:'Link',options:'User',label:'User phụ trách',default:doc.owner_user},
                    {fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý',default:doc.due_date},
                    {fieldname:'notes',fieldtype:'Small Text',label:'Kết quả xử lý (bắt buộc khi Completed)',default:doc.notes}],'update_action_item',{action_name:id},'Cập nhật hành động',doc);
            });
            $('#btn-add-action').off('click.m6').on('click.m6',()=>{if(current())newAction();});
            $('#btn-create-exception').off('click.m6').on('click.m6',()=>{if(current())prompt([
                {fieldname:'exception_type',fieldtype:'Select',label:'Loại sự cố',options:'ETA Delay\nMissing Document\nCustoms Hold\nCustoms Overdue\nCost Variance\nDemurrage/Detention Risk\nWarehouse Discrepancy\nWarehouse Not Ready\nStale Tracking',reqd:1},
                {fieldname:'severity',fieldtype:'Select',label:'Mức độ',options:'Info\nWarning\nHigh\nCritical',default:'Warning',reqd:1},
                {fieldname:'title',fieldtype:'Data',label:'Tiêu đề',reqd:1},{fieldname:'description',fieldtype:'Small Text',label:'Evidence / mô tả',reqd:1},
                {fieldname:'assigned_to',fieldtype:'Link',options:'User',label:'User phụ trách'},{fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý'}
            ],'raise_exception_from_rule',{case_id:caseId,rule_code:'',source_module:'Manual'},'Khai báo sự cố');});
        }catch(e){if(current()){
            $('#tc-exceptions-body,#tc-actions-body').html('<div class="text-danger">'+esc(e.message)+'</div>');
            $('#tc-exceptions-badge,#tc-open-exceptions-badge').text('Chưa xác minh');
            $('#btn-add-action,#btn-create-exception').off('click.m6');
        }}
    }
    root.LogisticsExceptionUI={request,load,renderExceptions,renderActions};
})(window,frappe);
