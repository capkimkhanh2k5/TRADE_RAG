(function(root,frappe){
    'use strict';
    const API='logistics_wizard.exception_engine.api.';
    const esc=v=>frappe.utils.escape_html(String(v==null?'':v));
    const request=(name,args,write=false)=>new Promise((resolve,reject)=>frappe.call({method:API+name,args,type:write?'POST':'GET',freeze:write,
        callback:r=>r && r.message && !r.exc?resolve(r.message):reject(new Error('Không xác minh được phản hồi M6.')),
        error:()=>reject(new Error('Yêu cầu M6 bị từ chối hoặc mất kết nối. Làm mới để xác minh trước khi thử lại.'))}));
    const select=(c,s)=>c && c.wrapper?root.jQuery(c.wrapper).find(s):(c && c.$el?c.$el(s):root.jQuery(s));
    const readDoc=(doctype,name)=>new Promise((resolve,reject)=>frappe.call({method:'frappe.client.get',args:{doctype,name},type:'GET',
        callback:r=>r && r.message && !r.exc ? resolve(r.message) : reject(new Error('Chưa đọc được thông tin hiện tại. Hãy làm mới.')),
        error:()=>reject(new Error('Không đọc được chứng từ hiện tại. Kiểm tra quyền hoặc kết nối rồi thử lại.'))}));
    const button=(name,id,label)=>`<button class="btn btn-xs btn-default" data-m6="${name}" data-id="${esc(id)}">${esc(label)}</button>`;
    const isManager=()=>frappe.session && (frappe.session.user==='Administrator' || (Array.isArray(frappe.user_roles) && (frappe.user_roles.includes('System Manager') || frappe.user_roles.includes('Logistics Manager'))));
    function renderExceptions(summary,actions=[]){
        const evidence=summary.health?'<details><summary>Health: '+esc(summary.health.status)+' — Chi tiết đánh giá</summary><ul>'+(summary.health.reasons||[]).map(r=>'<li>'+esc(r)+'</li>').join('')+'</ul></details>':'';
        return evidence+(summary.items.map(e=>`<div class="tc-exception-item ${e.severity==='CRITICAL'?'critical':'warning'}" data-exc-id="${esc(e.id)}">
            <div class="tc-exc-header"><span class="badge ${['CRITICAL','HIGH'].includes(e.severity)?'badge-danger':'badge-warning'}">${esc(e.severity)}</span> ${button('exception',e.id,e.id)}</div>
            <div class="tc-exc-title">${esc(e.title)}</div><div class="tc-exc-meta">${esc(e.owner)} (${esc(e.department)}) · ${esc(e.due_date||'Chưa đặt hạn')} · ${esc(e.status)} ${esc(e.shipment_tracking||'')}</div>
            ${(e.responsibilities||[]).length?'<div class="tc-exc-meta">Trách nhiệm: '+e.responsibilities.map(r=>esc(r.label)).join(' · ')+'</div>':''}
            ${e.can_write?'<div class="tc-m6-controls">'+(e.port_lead_assignment?button('port-lead',e.id,'Phân công khẩn cấp: Port Lead'):'')+(e.responsibilities||[]).map((r,i)=>button('warehouse-'+i,e.id,(actions.some(a=>a.shipment_exception===e.id && a.action===r.action_title)?'Xem việc: ':'Giao việc: ')+r.label)).join('')+button('assign',e.id,'Phân công / trạng thái')+button('escalate',e.id,'Escalate')+button('resolve',e.id,'Resolve / Close')+button('new-action',e.id,'Giao việc')+'</div>':''}</div>`).join('') || '<div class="text-muted">Không có sự cố đang hoạt động. Kiểm tra health/evidence trước khi kết luận an toàn.</div>');
    }
    function renderActions(actions){
        const showCompletedToggle=`<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;gap:6px;flex-wrap:wrap;">
            <button type="button" class="btn btn-xs btn-default" id="btn-admin-workload-sla">Workload &amp; SLA nhân sự</button>
            <button type="button" class="btn btn-xs btn-default" id="btn-toggle-completed-actions">Xem việc đã đóng / Reopen</button>
        </div>`;
        return showCompletedToggle+(actions.map(a=>`<div class="tc-action-item" data-action-id="${esc(a.id)}"><div class="tc-action-date">${esc(a.date||'Chưa đặt hạn')}</div><div class="tc-action-desc">${button('action',a.id,a.action)}</div>
            <div class="tc-action-dept">${esc(a.department)} · ${esc(a.owner)} · ${esc(a.status)} ${esc(a.shipment_exception||'')} ${a.can_write && !['Completed','Cancelled'].includes(a.status)?button('update-action',a.id,'Cập nhật'):''} ${['Completed','Cancelled'].includes(a.status) && isManager()?button('reopen-action',a.id,'Mở lại (Manager)'):''}</div></div>`).join('') || '<div class="text-muted">Không có hành động đang mở.</div>');
    }
    async function load(c,caseId,ticket){
        const $=s=>select(c,s),current=()=>ticket===c._m6Ticket && c.currentCaseId===caseId;
        const refresh=()=>c.load_case(caseId);
        try{
            const [summary,actions]=await Promise.all([request('get_case_exceptions_summary',{case_id:caseId}),request('get_case_action_items',{case_id:caseId,include_completed:c._showCompletedActions?1:0})]);
            if(!current())return;
            $('#tc-exceptions-body').html(renderExceptions(summary,actions));$('#tc-actions-body').html(renderActions(actions));
            $('#tc-exceptions-badge,#tc-open-exceptions-badge').text(`${summary.total_open} Open (${summary.overdue} Quá hạn)`);
            const focusExc=c.wrapper && c.wrapper.pendingFocusException;
            const focusAct=c.wrapper && c.wrapper.pendingFocusAction;
            if(focusExc || focusAct){
                const $target=focusAct ? $(`[data-action-id="${focusAct}"]`) : $(`[data-exc-id="${focusExc}"]`);
                if($target.length){
                    $target.css({outline:'2px solid #2563eb',background:'#eff6ff',borderRadius:'6px'});
                    if($target[0] && $target[0].scrollIntoView)$target[0].scrollIntoView({behavior:'smooth',block:'center'});
                }
                if(c.wrapper){c.wrapper.pendingFocusException=null;c.wrapper.pendingFocusAction=null;}
            }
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
                if(method==='update_action_item'){delete v.action_title_ro;for(const key of ['owner_user','due_date','notes'])if(v[key]==='')delete v[key];}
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
                if(action==='reopen-action')prompt([
                    {fieldname:'reason',fieldtype:'Small Text',label:'Lý do mở lại (Audit Log)',reqd:1},
                    {fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý mới (tùy chọn)'}
                ],'reopen_action_item',{action_name:id},'Mở lại Action Item (Manager Audit)');
            });
            $('#btn-toggle-completed-actions').off('click.m6').on('click.m6',()=>{
                if(!current())return;
                c._showCompletedActions=!c._showCompletedActions;
                load(c,caseId,ticket);
            });
            $('#btn-admin-workload-sla').off('click.m6').on('click.m6',async()=>{
                if(!current())return;
                try{
                    const res=await request('get_admin_workload_sla',{});
                    const s=res.summary||{};
                    const wRows=(res.workload||[]).map(r=>`<tr>
                        <td><strong>${esc(r.display_name)}</strong><br><small class="text-muted">${esc((r.departments||[]).join(', ')||'Logistics')}</small></td>
                        <td class="text-right">${r.open_actions}</td>
                        <td class="text-right" style="color:${r.overdue_actions?'#b91c1c':'inherit'};font-weight:${r.overdue_actions?'700':'400'}">${r.overdue_actions}</td>
                        <td class="text-right">${r.open_exceptions} (${r.critical_exceptions} Critical)</td>
                        <td class="text-right" style="color:${r.overdue_exceptions?'#b91c1c':'inherit'};font-weight:${r.overdue_exceptions?'700':'400'}">${r.overdue_exceptions}</td>
                    </tr>`).join('') || '<tr><td colspan="5" class="text-muted">Không có việc hoặc sự cố tồn đọng.</td></tr>';
                    const oRows=(res.overdue_items||[]).slice(0,12).map(o=>`<li><span class="badge badge-danger">${esc(o.kind)}</span> <strong>${esc(o.case_id)}</strong> — ${esc(o.title)} (${esc(o.owner)} · Hạn ${esc(o.due_date)}) <a href="${esc(o.deep_link)}">Mở &rarr;</a></li>`).join('');
                    frappe.msgprint({
                        title:__('Bảng tổng hợp Workload & SLA nhân sự'),
                        wide:true,
                        message:`<div style="font-size:12px;">
                            <p>Đang mở: <strong>${s.total_open_actions||0}</strong> Action Items (<span style="color:#b91c1c">${s.total_overdue_actions||0} quá hạn</span>) · <strong>${s.total_open_exceptions||0}</strong> Exceptions (<span style="color:#b91c1c">${s.total_overdue_exceptions||0} quá hạn</span>, ${s.total_critical_exceptions||0} Critical)</p>
                            <table class="table table-bordered table-condensed"><thead><tr><th>Nhân sự / Phòng ban</th><th class="text-right">Việc mở</th><th class="text-right">Việc quá hạn</th><th class="text-right">Sự cố mở</th><th class="text-right">Sự cố quá hạn</th></tr></thead><tbody>${wRows}</tbody></table>
                            ${oRows?`<h6>Danh sách quá hạn cần xử lý ngay:</h6><ul style="padding-left:18px;">${oRows}</ul>`:''}
                        </div>`
                    });
                }catch(err){frappe.msgprint(esc(err.message));}
            });
            const d=c.currentData||{};
            const docPct=Number((d.document_readiness||{}).readiness_pct??0);
            const custSt=String((d.customs_readiness||{}).status||'').toUpperCase();
            const whSt=String((d.warehouse_readiness||{}).receiving_status||'').toUpperCase();
            const costSt=String((d.cost_summary||{}).cost_finalization_status||'').toUpperCase();
            const QUICK_CARDS=[
                {card:'#tc-documents-card',dept:'Logistics',title:'Bổ sung & duyệt chứng từ thiếu cho '+caseId,
                    needs:()=>docPct<100},
                {card:'#tc-customs-card',dept:'Customs',title:'Xử lý thông quan tờ khai hải quan cho '+caseId,
                    needs:()=>custSt!=='CLEARED'},
                {card:'#tc-warehouse-card',dept:'Warehouse',title:'Hoàn tất nhập kho & Submit Purchase Receipt cho '+caseId,
                    needs:()=>whSt!=='COMPLETED'},
                {card:'#tc-cost-card',dept:'Accounting',title:'Đối soát hóa đơn & chốt Landed Cost (LCV) cho '+caseId,
                    needs:()=>costSt!=='FINALIZED'}
            ];
            QUICK_CARDS.forEach(cfg=>{
                const $hdr=$(cfg.card+' .tc-card-header');
                if(!$hdr.length)return;
                $hdr.find('.tc-quick-assign-btn').remove();
                const existing=actions.find(a=>a.department===cfg.dept);
                if(existing){
                    $hdr.append(`<button type="button" class="btn btn-xs btn-default tc-quick-assign-btn" data-dept="${esc(cfg.dept)}" data-action-id="${esc(existing.id)}" title="Xem / sửa việc đã giao">${esc('Đã giao: '+existing.owner)} &#10003;</button>`);
                }else if(cfg.needs()){
                    $hdr.append(`<button type="button" class="btn btn-xs btn-primary tc-quick-assign-btn" data-dept="${esc(cfg.dept)}" data-default-title="${esc(cfg.title)}" title="Giao việc nhanh cho bộ phận ${esc(cfg.dept)}">Giao việc nhanh</button>`);
                }
            });
            $('#tab-pane-trade-case').off('click.m6Quick').on('click.m6Quick','.tc-quick-assign-btn',async function(e){
                e.preventDefault();e.stopPropagation();
                if(!current())return;
                const $btn=root.jQuery(this),dept=$btn.attr('data-dept'),actionId=$btn.attr('data-action-id'),defTitle=$btn.attr('data-default-title')||'';
                if(actionId){
                    let doc;
                    try{doc=await readDoc('Trade Action Item',actionId);}
                    catch(err){if(current())frappe.msgprint(esc(err.message));return;}
                    if(!current())return;
                    prompt([
                        {fieldname:'action_title_ro',fieldtype:'Data',label:'Nội dung xử lý',default:doc.action_title,read_only:1},
                        {fieldname:'status',fieldtype:'Select',options:'Open\nIn Progress\nCompleted\nCancelled',label:'Trạng thái',reqd:1,default:doc.status},
                        {fieldname:'owner_user',fieldtype:'Link',options:'User',label:'Người phụ trách',default:doc.owner_user},
                        {fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý',default:doc.due_date},
                        {fieldname:'notes',fieldtype:'Small Text',label:'Ghi chú / kết quả xử lý',default:doc.notes}
                    ],'update_action_item',{action_name:actionId},'Chi tiết việc đã giao ('+dept+')',doc);
                }else{
                    const matchingExc=(summary.items||[]).find(ex=>ex.department===dept);
                    prompt([
                        {fieldname:'action_title',fieldtype:'Data',label:'Nội dung xử lý',reqd:1,default:defTitle},
                        {fieldname:'owner_user',fieldtype:'Link',options:'User',label:'Người phụ trách (User đang hoạt động)',reqd:1},
                        {fieldname:'shipment_exception',fieldtype:'Link',options:'Shipment Exception',label:'Sự cố liên quan (nếu có)',default:matchingExc?matchingExc.id:undefined,get_query:()=>({filters:{trade_case:caseId}})},
                        {fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý',reqd:1,default:frappe.datetime.add_days(frappe.datetime.get_today(),2)},
                        {fieldname:'priority',fieldtype:'Select',options:'Low\nMedium\nHigh\nUrgent',default:'High',label:'Ưu tiên'},
                        {fieldname:'notes',fieldtype:'Small Text',label:'Ghi chú'}
                    ],'create_action_item',{case_id:caseId,department:dept},'Giao việc nhanh: '+dept);
                }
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
