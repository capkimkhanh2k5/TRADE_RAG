(function(root,frappe){
    'use strict';
    const API='logistics_wizard.exception_engine.api.';
    const esc=v=>frappe.utils.escape_html(String(v==null?'':v));
    const request=(name,args,write=false)=>new Promise((resolve,reject)=>frappe.call({method:API+name,args,type:write?'POST':'GET',freeze:write,
        callback:r=>r && r.message && !r.exc?resolve(r.message):reject(new Error('Không xác minh được phản hồi M6.')),
        error:()=>reject(new Error('Yêu cầu M6 bị từ chối hoặc mất kết nối. Làm mới để xác minh trước khi thử lại.'))}));
    const userQuery=()=>({filters:{enabled:1,name:['!=','Guest']}});
    const select=(c,s)=>c && c.wrapper?root.jQuery(c.wrapper).find(s):(c && c.$el?c.$el(s):root.jQuery(s));
    const isManager=()=>frappe.session && (frappe.session.user==='Administrator' || (Array.isArray(frappe.user_roles) && (frappe.user_roles.includes('System Manager') || frappe.user_roles.includes('Logistics Manager'))));
    const readDoc=(doctype,name)=>new Promise((resolve,reject)=>frappe.call({method:'frappe.client.get',args:{doctype,name},type:'GET',
        callback:r=>r && r.message && !r.exc ? resolve(r.message) : reject(new Error('Chưa đọc được thông tin hiện tại. Hãy làm mới.')),
        error:()=>reject(new Error('Không đọc được chứng từ hiện tại. Kiểm tra quyền hoặc kết nối rồi thử lại.'))}));
    const BTN_META = {
        exception: {cls: 'm6-doc-chip', icon: '<i class="fa fa-external-link m6-chip-icon"></i> ', tip: 'Mở biểu mẫu Shipment Exception'},
        action: {cls: 'm6-doc-chip', icon: '<i class="fa fa-external-link m6-chip-icon"></i> ', tip: 'Mở biểu mẫu Trade Action Item'},
        assign: {cls: 'm6-btn-assign', icon: '<i class="fa fa-user-plus"></i> ', tip: 'Phân công người phụ trách sự cố'},
        escalate: {cls: 'm6-btn-escalate', icon: '<i class="fa fa-level-up"></i> ', tip: 'Chuyển cấp xử lý sự cố'},
        resolve: {cls: 'm6-btn-resolve', icon: '<i class="fa fa-check-circle"></i> ', tip: 'Xác nhận kết quả & đóng sự cố'},
        'new-action': {cls: 'm6-btn-new-action', icon: '<i class="fa fa-plus"></i> ', tip: 'Giao công việc xử lý khác'}
    };
    const button=(name,id,label)=>{
        const meta = BTN_META[name] || {cls: '', icon: '', tip: ''};
        const clsAttr = meta.cls ? (' ' + meta.cls) : '';
        const titleAttr = meta.tip ? ` title="${esc(meta.tip)}"` : '';
        return `<button type="button" class="btn btn-xs btn-default${clsAttr}" data-m6="${name}" data-id="${esc(id)}"${titleAttr}>${meta.icon}${esc(label)}</button>`;
    };
    const SEVERITY_LABEL={CRITICAL:'Nghiêm trọng',HIGH:'Cao',WARNING:'Cảnh báo',INFO:'Thông tin',Critical:'Nghiêm trọng',High:'Cao',Warning:'Cảnh báo',Info:'Thông tin'};
    const STATUS_LABEL={Open:'Đang mở',Investigating:'Đang điều tra',Acknowledged:'Đã tiếp nhận','Pending Vendor':'Chờ đối tác',Escalated:'Đã chuyển cấp',Resolved:'Đã xử lý',Closed:'Đã đóng','In Progress':'Đang thực hiện',Completed:'Hoàn thành',Cancelled:'Đã hủy'};
    const HEALTH_LABEL={Healthy:'Ổn định',Attention:'Cần chú ý',Critical:'Nghiêm trọng'};
    const DEPT_LABEL={Logistics:'Điều vận',Customs:'Hải quan',Warehouse:'Kho vận',Accounting:'Kế toán',Operations:'Vận hành',Management:'Quản lý',Procurement:'Mua hàng'};
    const mapSeverity=v=>SEVERITY_LABEL[v]||v||'';
    const mapStatus=v=>STATUS_LABEL[v]||v||'';
    const mapHealth=v=>HEALTH_LABEL[v]||v||'';
    const mapDept=v=>DEPT_LABEL[v]||v||'';
    const mapOwner=v=>(!v||v==='Unassigned')?'Chưa phân công':v;
    async function newAction(caseId,exceptionId,suggestion={},onSaved){
        await frappe.model.with_doctype('Trade Action Item');
        const departments=(frappe.get_meta('Trade Action Item').fields.find(f=>f.fieldname==='department').options||'').split('\n');
        return frappe.prompt([
            {fieldname:'action_title',fieldtype:'Data',label:'Nội dung xử lý',reqd:1,default:suggestion.action_title,read_only:suggestion.responsibility?1:0},
            {fieldname:'department',fieldtype:'Select',label:'Phòng ban',options:departments.map(value=>({value,label:DEPT_LABEL[value]||({Purchasing:'Mua hàng',Sales:'Kinh doanh'}[value])||value})),default:suggestion.department||'Logistics',reqd:1},
            {fieldname:'owner_user',fieldtype:'Link',options:'User',label:'Người thực hiện công việc',reqd:1,get_query:userQuery},
            {fieldname:'shipment_exception',fieldtype:'Link',options:'Shipment Exception',label:'Sự cố liên quan',default:exceptionId||undefined,read_only:exceptionId?1:0,get_query:()=>({filters:{trade_case:caseId}})},
            {fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý',reqd:1},
            {fieldname:'priority',fieldtype:'Select',options:[{label:'Thấp',value:'Low'},{label:'Trung bình',value:'Medium'},{label:'Cao',value:'High'},{label:'Khẩn cấp',value:'Urgent'}],default:suggestion.priority||'Medium',label:'Mức ưu tiên'},
            {fieldname:'notes',fieldtype:'Small Text',label:'Nội dung / ghi chú',default:suggestion.notes}
        ],async v=>{
            try{
                const result=await request('create_action_item',{case_id:caseId,...v},true);
                if(result.success===false)throw new Error(result.error||'Không thể lưu công việc.');
                if(onSaved)onSaved();
                if(result.created===false)await frappe.set_route('Form','Trade Action Item',result.name);
                else frappe.show_alert({message:'Đã lưu công việc '+result.name,indicator:'green'});
            }catch(error){frappe.msgprint(esc(error.message));}
        },suggestion.action_title?'Xác nhận nội dung giao việc':'Giao việc thủ công','Lưu');
    }
    const formatDiscrepancy = text => {
        const raw = String(text || '');
        const m = raw.match(/DISCREPANCY DETECTED\s*\(Expected:\s*([^/]+)\/\s*Received:\s*([^/]+)\/\s*Missing:\s*([^/]+)\/\s*Damaged:\s*([^)]+)\)/i);
        if (m) return `Bất thường nhập kho: Dự kiến ${m[1].trim()} · Thực nhận ${m[2].trim()} · Thiếu ${m[3].trim()} · Hỏng ${m[4].trim()}`;
        return raw;
    };
    const dedupeBlockers = blockers => {
        const list = (blockers || []).map(b => String(b || '').trim()).filter(Boolean);
        return list.filter((item, idx) => {
            const norm = item.replace(/^Chưa hoàn thành công việc bắt buộc:\s*/i, 'Chưa hoàn thành công việc: ');
            return list.findIndex(other => other.replace(/^Chưa hoàn thành công việc bắt buộc:\s*/i, 'Chưa hoàn thành công việc: ') === norm) === idx;
        });
    };
    const actionPillClass = status => status === 'Completed' ? 'done' : status === 'In Progress' ? 'progress' : status === 'Open' ? 'open' : '';
    function renderExceptions(summary,actions=[],readOnly=false){
        const evidence=summary.health?'<details style="margin-bottom:8px"><summary style="cursor:pointer;font-size:12px;font-weight:600;color:#475569">Tình trạng hồ sơ: '+esc(mapHealth(summary.health.status))+' — Chi tiết đánh giá</summary><ul style="margin:4px 0 0 18px;font-size:12px">'+(summary.health.reasons||[]).map(r=>'<li>'+esc(r)+'</li>').join('')+'</ul></details>':'';
        return evidence+(summary.items.map(e=>{
            const linked = actions.filter(a=>a.shipment_exception===e.id);
            const completed = e.action_progress?.completed ?? linked.filter(a=>a.status==='Completed').length;
            const total = Math.max(e.action_progress?.total || 0, linked.length);
            const pct = total > 0 ? Math.round((completed * 100) / total) : 0;
            const blockers = dedupeBlockers(e.resolution_blockers);
            const canMutate = !readOnly && e.can_write;
            const primaryCauseBtns = [
                e.rule_code==='RULE_07_COST_NOT_FINALIZED' ? workflowButton('purchase-receipt','Xác minh PR')+workflowButton('cost-dashboard','Mở phân bổ chi phí LCV') : '',
                canMutate && e.port_lead_assignment ? button('port-lead',e.id,'Phân công khẩn cấp: Phụ trách cảng') : '',
                canMutate ? (e.responsibilities||[]).map((r,i)=>button('warehouse-'+i,e.id,(linked.some(a=>a.action===r.action_title)?'Xem việc: ':'Giao việc: ')+r.label)).join('') : ''
            ].filter(Boolean).join('');
            const lifecycleBtns = canMutate
                ? button('assign',e.id,'Phân công sự cố')+button('escalate',e.id,'Chuyển cấp xử lý')+button('resolve',e.id,'Xác nhận xử lý')+button('new-action',e.id,'Giao công việc khác')
                : '';
            const aiBtn = root.LogisticsBusinessAI
                ? root.LogisticsBusinessAI.button('exception',summary.case_id,e.id,readOnly?'AI phân tích':'AI xử lý',{closed:readOnly,title:readOnly?'AI phân tích sự cố (chỉ đọc)':'AI soạn công việc & đề xuất xử lý sự cố'})
                : '';
            return `<div class="m6-incident-card ${e.severity==='CRITICAL'?'critical':''}" data-exc-id="${esc(e.id)}">
                <div class="m6-incident-top">
                    <div class="m6-incident-badges">
                        <span class="badge ${['CRITICAL','HIGH'].includes(e.severity)?'badge-danger':'badge-warning'}">${esc(mapSeverity(e.severity))}</span>
                        ${button('exception',e.id,e.id)}
                        <span class="m6-status-tag">${esc(mapStatus(e.status))}</span>
                    </div>
                    ${aiBtn}
                </div>
                <div class="m6-incident-title">${esc(formatDiscrepancy(e.title))}</div>
                <div class="m6-incident-meta">
                    <span><strong>Phụ trách:</strong> ${esc(mapOwner(e.owner))} (${esc(mapDept(e.department))})</span>
                    <span><strong>Hạn xử lý:</strong> ${esc(e.due_date||'Chưa đặt hạn')}</span>
                    ${e.shipment_tracking?`<span><strong>Vận đơn:</strong> ${esc(e.shipment_tracking)}</span>`:''}
                </div>
                ${blockers.length?`<div class="m6-blocker-box"><strong>Lý do chưa được phép đóng sự cố:</strong><ul>${blockers.map(b=>'<li>'+esc(b)+'</li>').join('')}</ul></div>`:''}
                <div class="m6-progress-wrap">
                    <div class="m6-progress-head"><span>Tiến độ công việc liên quan</span><span>${completed}/${total} hoàn thành</span></div>
                    <div class="m6-progress-bar-track"><div class="m6-progress-bar-fill" style="width:${pct}%"></div></div>
                    ${linked.length?renderActions(linked, true, readOnly):'<div class="text-muted" style="font-size:11.5px">Chưa có công việc nào được giao cho sự cố này.</div>'}
                </div>
                ${primaryCauseBtns?`<div class="m6-primary-causes">${primaryCauseBtns}</div>`:''}
                ${lifecycleBtns?`<div class="tc-m6-controls">${lifecycleBtns}</div>`:''}
            </div>`;
        }).join('') || '<div class="text-muted">Không có sự cố đang hoạt động. Kiểm tra tình trạng hồ sơ và bằng chứng trước khi kết luận an toàn.</div>');
    }
    function renderActions(actions, compact = false, readOnly = false){
        return actions.map(a=>`<div class="tc-action-item" data-action-id="${esc(a.id)}" style="${compact?'padding:6px 8px;margin-bottom:5px;':''}">
            <div class="tc-action-top">
                <div>${button('action',a.id,a.action)}</div>
                <span class="tc-action-pill ${actionPillClass(a.status)}">${esc(mapStatus(a.status))}</span>
            </div>
            <div class="tc-action-dept">${esc(mapDept(a.department))} · Thực hiện: ${esc(mapOwner(a.owner))} · Hạn: ${esc(a.date||'Chưa đặt hạn')}${a.shipment_exception?' · '+esc(a.shipment_exception):''} ${(!readOnly && a.can_write && !['Completed','Cancelled'].includes(a.status))?button('update-action',a.id,'Cập nhật'):''} ${(!readOnly && ['Completed','Cancelled'].includes(a.status) && isManager())?button('reopen-action',a.id,'Mở lại (Manager)'):''}</div>
            ${a.notes?`<div class="text-muted" style="font-size:11.5px;margin-top:3px"><strong>${a.status==='Completed'?'Kết quả thực hiện:':'Mô tả / hướng dẫn:'}</strong> ${esc(a.notes)}</div>`:''}
        </div>`).join('') || '<div class="text-muted">Chưa có công việc nào.</div>';
    }
    async function load(c,caseId,ticket){
        const $=s=>select(c,s),current=()=>ticket===c._m6Ticket && c.currentCaseId===caseId;
        const refresh=()=>c.load_case(caseId,false);
        const isClosed = Boolean(c._caseClosed);
        try{
            const [summary,actions]=await Promise.all([request('get_case_exceptions_summary',{case_id:caseId}),request('get_case_action_items',{case_id:caseId,include_completed:1})]);
            if(!current())return;
            $('#tc-exceptions-body').html(renderExceptions(summary,actions,isClosed));
            const visibleActions = c._hideCompletedActions ? actions.filter(a=>!['Completed','Cancelled'].includes(a.status)) : actions;
            const workloadBtn = isManager() ? '<button type="button" class="btn btn-xs btn-default" id="btn-admin-workload-sla">Workload &amp; SLA nhân sự</button>' : '';
            const toggleCompletedBtn = `<button type="button" class="btn btn-xs btn-default" id="btn-toggle-completed-actions">${c._hideCompletedActions ? 'Xem việc đã đóng / Reopen' : 'Ẩn việc đã đóng'}</button>`;
            const addBtn = !isClosed ? '<button class="btn btn-xs btn-default" id="btn-add-action"><i class="fa fa-plus"></i> Giao công việc</button>' : '';
            const addActionToolbar = `<div class="m46-toolbar"><div class="m46-actions-left"><span class="text-muted" style="font-size:11.5px">Theo dõi đầu việc M6 theo từng sự cố</span></div><div class="m46-actions-right" style="display:flex;gap:6px;flex-wrap:wrap;">${workloadBtn}${toggleCompletedBtn}${addBtn}</div></div>`;
            $('#tc-actions-body').html(addActionToolbar + renderActions(visibleActions, false, isClosed));
            if(root.LogisticsBusinessAI){
                const steps=c.currentData?.next_steps||[];
                const addCostBtn = !isClosed ? '<button class="btn btn-xs btn-default" id="btn-add-cost"><i class="fa fa-plus"></i> Thêm chi phí</button>' : '';
                $('#tc-cost-body .m46-business-controls').remove();
                $('#tc-cost-body').prepend(root.LogisticsBusinessAI.controls('cost',caseId,'',steps,{closed:isClosed,extraHtml:addCostBtn,hideAi:true}));
                const createExcBtn = !isClosed ? '<button class="btn btn-xs btn-default" id="btn-create-exception"><i class="fa fa-exclamation-triangle"></i> Khai báo sự cố</button>' : '';
                $('#tc-exceptions-body').prepend(root.LogisticsBusinessAI.controls('exception',caseId,'',steps,{closed:isClosed,extraHtml:createExcBtn,hideAi:true}));
                if(root.LogisticsBusinessAI.mountHeaderButton){
                    root.LogisticsBusinessAI.mountHeaderButton($('#tc-cost-card .tc-card-header'), root.LogisticsBusinessAI.button('cost',caseId,'','AI',{closed:isClosed,title:'AI phân tích chi phí & đề xuất phân bổ LCV'}));
                    root.LogisticsBusinessAI.mountHeaderButton($('#tc-exceptions-card .tc-card-header'), root.LogisticsBusinessAI.button('exception',caseId,'','AI',{closed:isClosed,title:'AI rà soát sự cố & công việc của hồ sơ'}));
                }
            }
            const focusExc = c.wrapper && c.wrapper.pendingFocusException;
            const focusAct = c.wrapper && c.wrapper.pendingFocusAction;
            if(focusExc || focusAct){
                const $target = focusAct ? $(`[data-action-id="${focusAct}"]`) : $(`[data-exc-id="${focusExc}"]`);
                if($target.length){
                    $target.css({outline:'2px solid #2563eb',background:'#eff6ff',borderRadius:'6px'});
                    if($target[0] && $target[0].scrollIntoView) $target[0].scrollIntoView({behavior:'smooth',block:'center'});
                }
                if(c.wrapper){ c.wrapper.pendingFocusException=null; c.wrapper.pendingFocusAction=null; }
            }
            if(!c._m46Realtime && frappe.realtime){
                c._m46Realtime=event=>{if(event.case_id===c.currentCaseId){
                    if(event.message)frappe.show_alert({message:event.message,indicator:'blue'});
                    c.load_case(event.case_id,false);
                }};
                frappe.realtime.on('m46_workflow_updated',c._m46Realtime);
            }
            if(frappe.realtime?.doc_subscribe)frappe.realtime.doc_subscribe('Trade Case',caseId);
            $('#tc-exceptions-badge,#tc-open-exceptions-badge').text(`${summary.total_open} Đang mở (${summary.overdue} quá hạn)`);
            const write=async(name,args)=>{
                if(!current() || c._m6Busy)return;
                c._m6Busy=true;
                try{const result=await request(name,args,true);if(result.success===false)throw new Error(result.error||'Không thể lưu M6.');if(!current())return;refresh();
                    if(name==='create_action_item' && result.created===false)frappe.set_route('Form','Trade Action Item',result.name);}
                catch(e){frappe.msgprint(esc(e.message));refresh();}
                finally{c._m6Busy=false;}
            };
            const prompt=(fields,method,args,title,original)=>frappe.prompt(fields.map(f=>f.options==='User'?{...f,get_query:userQuery}:f),v=>{
                if(original){
                    const changed=Object.keys(v).some(key=>String(v[key]||'')!==String(original[key]||''));
                    if(!changed)return;
                    for(const key of Object.keys(v))if(String(v[key]||'')===String(original[key]||'') && !(method==='assign_exception' && ['assigned_to','status'].includes(key)))delete v[key];
                }
                if(method==='update_action_item'){delete v.action_title_ro;for(const key of ['owner_user','due_date','notes'])if(v[key]==='')delete v[key];}
                write(method,{...args,...v});
            },title,'Lưu');
            const openNewAction=(exceptionId,responsibility)=>newAction(caseId,exceptionId,
                responsibility?{...responsibility,responsibility:true,department:'Warehouse'}:{},refresh);
            $('#tc-exceptions-body,#tc-actions-body').off('click.m6').on('click.m6','[data-m6]',async function(){
                if(!current())return;
                const el=root.jQuery(this),id=el.attr('data-id'),action=el.attr('data-m6');
                if(action==='exception'||action==='action'){frappe.set_route('Form',action==='exception'?'Shipment Exception':'Trade Action Item',id);return;}
                if(action==='new-action'){openNewAction(id);return;}
                const incident=summary.items.find(e=>e.id===id);
                if(action.startsWith('warehouse-')){
                    const responsibility=incident?.can_write && incident.responsibilities?.[Number(action.slice(10))];
                    if(!responsibility)return;
                    const existing=actions.find(a=>a.shipment_exception===id && a.action===responsibility.action_title);
                    if(existing)frappe.set_route('Form','Trade Action Item',existing.id);
                    else openNewAction(id,responsibility);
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
                    {fieldname:'assigned_to',fieldtype:'Link',options:'User',label:'Người phụ trách sự cố',reqd:1,default:doc.assigned_to},
                    {fieldname:'status',fieldtype:'Select',options:[{label:'Giữ nguyên trạng thái hiện tại',value:''},{label:'Đang mở',value:'Open'},{label:'Đang điều tra',value:'Investigating'},{label:'Đã tiếp nhận',value:'Acknowledged'},{label:'Chờ đối tác',value:'Pending Vendor'}],label:'Trạng thái (để trống nếu giữ chuyển cấp)',default:['Open','Investigating','Acknowledged','Pending Vendor'].includes(doc.status)?doc.status:'',description:'Hiện tại: '+esc(mapStatus(doc.status))},
                    {fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý',reqd:1,default:doc.due_date},{fieldname:'notes',fieldtype:'Small Text',label:'Ghi chú bổ sung'}
                ],'assign_exception',{exception_name:id},action==='port-lead'?'Phân công khẩn cấp: Phụ trách cảng':'Phân công sự cố',{assigned_to:doc.assigned_to,status:['Open','Investigating','Acknowledged','Pending Vendor'].includes(doc.status)?doc.status:'',due_date:doc.due_date,notes:''});
                if(action==='escalate')prompt([{fieldname:'escalated_to',fieldtype:'Link',options:'User',label:'Chuyển cấp tới'},
                    {fieldname:'reason',fieldtype:'Small Text',label:'Lý do'}],'escalate_exception',{exception_name:id},'Chuyển cấp xử lý');
                if(action==='resolve')prompt([{fieldname:'status',fieldtype:'Select',options:[{label:'Đã xử lý',value:'Resolved'},{label:'Đã đóng',value:'Closed'}],default:'Resolved',label:'Trạng thái'},
                    {fieldname:'resolution_notes',fieldtype:'Small Text',reqd:1,label:'Kết quả xử lý'}],'resolve_exception',{exception_name:id},'Xác nhận xử lý');
                if(action==='update-action')prompt([{fieldname:'status',fieldtype:'Select',options:[{label:'Đang mở',value:'Open'},{label:'Đang thực hiện',value:'In Progress'},{label:'Hoàn thành',value:'Completed'},{label:'Đã hủy',value:'Cancelled'}],label:'Trạng thái',reqd:1,default:doc.status},
                    {fieldname:'owner_user',fieldtype:'Link',options:'User',label:'Người thực hiện công việc',default:doc.owner_user},
                    {fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý',default:doc.due_date},
                    {fieldname:'notes',fieldtype:'Small Text',label:'Kết quả xử lý / ghi chú (bắt buộc khi Hoàn thành)',default:doc.notes}],'update_action_item',{action_name:id},'Cập nhật công việc',doc);
                if(action==='reopen-action')prompt([
                    {fieldname:'reason',fieldtype:'Small Text',label:'Lý do mở lại (Audit Log)',reqd:1},
                    {fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý mới (tùy chọn)'}
                ],'reopen_action_item',{action_name:id},'Mở lại Action Item (Manager Audit)');
            });
            $('#btn-toggle-completed-actions').off('click.m6').on('click.m6',()=>{
                if(!current())return;
                c._hideCompletedActions=!c._hideCompletedActions;
                load(c,caseId,ticket);
            });
            $('#btn-admin-workload-sla').off('click.m6').on('click.m6',async()=>{
                if(!current())return;
                try{
                    const res=await request('get_admin_workload_sla',{});
                    const s=res.summary||{};
                    const wRows=(res.workload||[]).map(r=>`<tr>
                        <td><strong>${esc(r.display_name)}</strong><br><small class="text-muted">${esc((r.departments||[]).map(mapDept).join(', ')||'Điều vận')}</small></td>
                        <td class="text-right">${r.open_actions}</td>
                        <td class="text-right" style="color:${r.overdue_actions?'#b91c1c':'inherit'};font-weight:${r.overdue_actions?'700':'400'}">${r.overdue_actions}</td>
                        <td class="text-right">${r.open_exceptions} (${r.critical_exceptions} Nghiêm trọng)</td>
                        <td class="text-right" style="color:${r.overdue_exceptions?'#b91c1c':'inherit'};font-weight:${r.overdue_exceptions?'700':'400'}">${r.overdue_exceptions}</td>
                    </tr>`).join('') || '<tr><td colspan="5" class="text-muted">Không có việc hoặc sự cố tồn đọng.</td></tr>';
                    const oRows=(res.overdue_items||[]).slice(0,12).map(o=>`<li><span class="badge badge-danger">${esc(o.kind)}</span> <strong>${esc(o.case_id)}</strong> — ${esc(o.title)} (${esc(mapOwner(o.owner))} · Hạn ${esc(o.due_date)}) <a href="${esc(o.deep_link)}">Mở &rarr;</a></li>`).join('');
                    frappe.msgprint({
                        title:__('Bảng tổng hợp Workload & SLA nhân sự'),
                        wide:true,
                        message:`<div style="font-size:12px;">
                            <p>Đang mở: <strong>${s.total_open_actions||0}</strong> Action Items (<span style="color:#b91c1c">${s.total_overdue_actions||0} quá hạn</span>) · <strong>${s.total_open_exceptions||0}</strong> Exceptions (<span style="color:#b91c1c">${s.total_overdue_exceptions||0} quá hạn</span>, ${s.total_critical_exceptions||0} Nghiêm trọng)</p>
                            <table class="table table-bordered table-condensed"><thead><tr><th>Nhân sự / Phòng ban</th><th class="text-right">Việc mở</th><th class="text-right">Việc quá hạn</th><th class="text-right">Sự cố mở</th><th class="text-right">Sự cố quá hạn</th></tr></thead><tbody>${wRows}</tbody></table>
                            ${oRows?`<h6>Danh sách quá hạn cần xử lý ngay:</h6><ul style="padding-left:18px;">${oRows}</ul>`:''}
                        </div>`
                    });
                }catch(err){frappe.msgprint(esc(err.message));}
            });
            const d=c.currentData||{};
            const isExportCase=String((d.header||{}).trade_type||'').toLowerCase()==='export';
            const docPct=Number((d.document_readiness||{}).percentage ?? (d.document_readiness||{}).readiness_pct ?? 0);
            const custSt=String((d.customs_readiness||{}).status||'').toUpperCase();
            const whSt=String((d.warehouse_readiness||{}).receiving_status||'').toUpperCase();
            const costSt=String((d.cost_summary||{}).cost_finalization_status||'').toUpperCase();
            const QUICK_CARDS=[
                {card:'#tc-documents-card',dept:'Logistics',title:'Bổ sung & duyệt chứng từ thiếu cho '+caseId,
                    needs:()=>docPct<100},
                {card:'#tc-customs-card',dept:'Customs',title:'Xử lý thông quan tờ khai hải quan cho '+caseId,
                    needs:()=>!['CLEARED','COMPLETED','APPROVED'].includes(custSt)},
                {card:'#tc-warehouse-card',dept:'Warehouse',title:'Hoàn tất nhập kho & Submit Purchase Receipt cho '+caseId,
                    needs:()=>!isExportCase && whSt!=='COMPLETED'},
                {card:'#tc-cost-card',dept:'Accounting',title:'Đối soát hóa đơn & chốt Landed Cost (LCV) cho '+caseId,
                    needs:()=>!['FINALIZED','ALLOCATED'].includes(costSt)}
            ];
            QUICK_CARDS.forEach(cfg=>{
                const $hdr=$(cfg.card+' .tc-card-header');
                if(!$hdr.length)return;
                $hdr.find('.tc-quick-assign-btn').remove();
                if(isClosed)return;
                const $right = (root.LogisticsBusinessAI && root.LogisticsBusinessAI.ensureHeaderRight)
                    ? root.LogisticsBusinessAI.ensureHeaderRight($hdr)
                    : $hdr;
                const existing=actions.find(a=>a.department===cfg.dept && !['Completed','Cancelled'].includes(a.status));
                const quickBtnHtml = existing
                    ? `<button type="button" class="btn btn-xs btn-default tc-quick-assign-btn" data-dept="${esc(cfg.dept)}" data-action-id="${esc(existing.id)}" title="Xem / sửa việc đã giao">${esc('Đã giao: '+mapOwner(existing.owner))} &#10003;</button>`
                    : (cfg.needs() ? `<button type="button" class="btn btn-xs btn-primary tc-quick-assign-btn" data-dept="${esc(cfg.dept)}" data-default-title="${esc(cfg.title)}" title="Giao việc nhanh cho bộ phận ${esc(mapDept(cfg.dept))}">Giao việc nhanh</button>` : '');
                if(!quickBtnHtml)return;
                const $aiAnchor = $right.find('[data-business-ai], #tc-btn-ai-doc-checklist, #tc-btn-ai-customs-draft').first();
                if($aiAnchor.length) root.jQuery(quickBtnHtml).insertBefore($aiAnchor);
                else $right.append(quickBtnHtml);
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
                        {fieldname:'status',fieldtype:'Select',options:[{label:'Đang mở',value:'Open'},{label:'Đang thực hiện',value:'In Progress'},{label:'Hoàn thành',value:'Completed'},{label:'Đã hủy',value:'Cancelled'}],label:'Trạng thái',reqd:1,default:doc.status},
                        {fieldname:'owner_user',fieldtype:'Link',options:'User',label:'Người thực hiện công việc',default:doc.owner_user},
                        {fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý',default:doc.due_date},
                        {fieldname:'notes',fieldtype:'Small Text',label:'Ghi chú / kết quả xử lý',default:doc.notes}
                    ],'update_action_item',{action_name:actionId},'Chi tiết việc đã giao ('+mapDept(dept)+')',doc);
                }else{
                    const matchingExc=(summary.items||[]).find(ex=>ex.department===dept);
                    prompt([
                        {fieldname:'action_title',fieldtype:'Data',label:'Nội dung xử lý',reqd:1,default:defTitle},
                        {fieldname:'owner_user',fieldtype:'Link',options:'User',label:'Người thực hiện công việc (User đang hoạt động)',reqd:1},
                        {fieldname:'shipment_exception',fieldtype:'Link',options:'Shipment Exception',label:'Sự cố liên quan (nếu có)',default:matchingExc?matchingExc.id:undefined,get_query:()=>({filters:{trade_case:caseId}})},
                        {fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý',reqd:1,default:frappe.datetime.add_days(frappe.datetime.get_today(),2)},
                        {fieldname:'priority',fieldtype:'Select',options:'Low\nMedium\nHigh\nUrgent',default:'High',label:'Ưu tiên'},
                        {fieldname:'notes',fieldtype:'Small Text',label:'Ghi chú'}
                    ],'create_action_item',{case_id:caseId,department:dept},'Giao việc nhanh: '+mapDept(dept));
                }
            });
            $('#btn-add-action').off('click.m6').on('click.m6',()=>{if(current())openNewAction();});
            $('#btn-create-exception').off('click.m6').on('click.m6',()=>{if(current())prompt([
                {fieldname:'exception_type',fieldtype:'Select',label:'Loại sự cố',options:[{label:'Chậm lịch tàu',value:'ETA Delay'},{label:'Thiếu chứng từ',value:'Missing Document'},{label:'Tắc nghẽn hải quan',value:'Customs Hold'},{label:'Quá hạn hải quan',value:'Customs Overdue'},{label:'Chênh lệch chi phí',value:'Cost Variance'},{label:'Rủi ro phí lưu bãi / lưu container',value:'Demurrage/Detention Risk'},{label:'Chênh lệch nhập kho',value:'Warehouse Discrepancy'},{label:'Kho chưa sẵn sàng',value:'Warehouse Not Ready'},{label:'Mất tín hiệu vận đơn',value:'Stale Tracking'}],reqd:1},
                {fieldname:'severity',fieldtype:'Select',label:'Mức độ',options:[{label:'Thông tin',value:'Info'},{label:'Cảnh báo',value:'Warning'},{label:'Cao',value:'High'},{label:'Nghiêm trọng',value:'Critical'}],default:'Warning',reqd:1},
                {fieldname:'title',fieldtype:'Data',label:'Tiêu đề',reqd:1},{fieldname:'description',fieldtype:'Small Text',label:'Bằng chứng / mô tả',reqd:1},
                {fieldname:'assigned_to',fieldtype:'Link',options:'User',label:'Người phụ trách sự cố'},{fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý'}
            ],'raise_exception_from_rule',{case_id:caseId,rule_code:'',source_module:'Manual'},'Khai báo sự cố');});
        }catch(e){if(current()){
            $('#tc-exceptions-body,#tc-actions-body').html('<div class="text-danger">'+esc(e.message)+'</div>');
            $('#tc-exceptions-badge,#tc-open-exceptions-badge').text('Chưa xác minh');
            $('#btn-add-action,#btn-create-exception').off('click.m6');
        }}
    }
    const workflowButton=(id,label)=>`<button class="btn btn-xs btn-default" data-workflow="${esc(id)}">${esc(label)}</button>`;
    async function executeStep(c, step){
        if(!step || step.case_id!==c.currentCaseId || step.blocked)return;
        if(step.kind==='tab'){
            if(c.unifiedHub)c.unifiedHub.switch_tab(step.tab,{case_id:step.case_id});
            else {frappe.route_options={case_id:step.case_id,tab:step.tab};await frappe.set_route('trade-cost-dashboard');}
            if(step.focus==='allocation')root.jQuery('#tcd-allocation-tbody')[0]?.scrollIntoView({block:'center'});
        }else if(step.kind==='section'){
            root.jQuery(c.wrapper).find('#'+step.section)[0]?.scrollIntoView({block:'center'});
        }else if(step.kind==='new'){
            await frappe.new_doc(step.doctype,step.defaults);
        }else if(step.name){
            await frappe.set_route('Form',step.doctype,step.name);
            if(step.kind==='inspection' && root.cur_frm?.doc.name===step.name){
                await frappe.require('warehouse_receiving.bundle.js');
                await root.LogisticsWarehouseUI.openInspection(root.cur_frm,Boolean(step.finalize));
            }
        }
    }
    function renderNextSteps(c,data){
        const panel=root.jQuery(c.wrapper), steps=data.next_steps||[];
        let box=panel.find('#tc-next-steps');
        if(!box.length){
            box=root.jQuery('<div id="tc-next-steps" class="tc-card" style="padding:12px 16px;margin:12px 0" aria-live="polite"></div>');
            const anchor=panel.find('#tc-current-stage-callout');
            if(anchor.length)anchor.after(box);else panel.find('#tab-pane-trade-case').prepend(box);
        }
        box.html('<strong>Bước xử lý tiếp theo</strong><div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:8px">'+steps.map(a=>
            '<div style="max-width:320px"><button class="btn btn-sm btn-default" data-workflow="'+esc(a.id)+'" '+(a.blocked?'disabled':'')+'>'+esc(a.label)+'</button>'+
            (a.reason?'<div class="text-muted small" style="margin-top:4px">'+esc(a.reason)+'</div>':'')+'</div>').join('')+'</div>');
        panel.off('click.m46Workflow').on('click.m46Workflow','[data-workflow]',function(){
            const step=steps.find(a=>a.id===root.jQuery(this).attr('data-workflow'));
            executeStep(c,step).catch(e=>frappe.msgprint(esc(e.message)));
        });
    }
    // Native forms use the same API and validator, with direct links to existing work.
    if(frappe.ui?.form?.on && !root.__m46NativeFormsRegistered){
        root.__m46NativeFormsRegistered=true;
        frappe.ui.form.on('Trade Action Item',{
            refresh(frm){frm.set_query('owner_user',userQuery);frm.set_df_property('owner_user','label','Người thực hiện công việc');}
        });
        frappe.ui.form.on('Shipment Exception',{
            async refresh(frm){
                frm.set_query('assigned_to',userQuery);frm.set_query('escalated_to',userQuery);
                frm.set_df_property('assigned_to','label','Người phụ trách sự cố');
                if(frm.is_new() || !frm.doc.trade_case)return;
                const id=frm.doc.name, cid=frm.doc.trade_case;
                frm.add_custom_button('AI hỗ trợ sự cố',()=>root.LogisticsBusinessAI.open('exception',cid,id));
                try{
                    const actions=await request('get_case_action_items',{case_id:cid,include_completed:1});
                    if(frm.doc.name!==id)return;
                    const linked=actions.filter(a=>a.shipment_exception===id);
                    const html='<div id="m6-native-actions"><strong>Công việc xử lý sự cố</strong>'+renderActions(linked)+'</div>';
                    frm.dashboard.add_section(html,'Tiến độ công việc');frm.dashboard.show();
                    frm.$wrapper.find('#m6-native-actions').off('click.m6Native').on('click.m6Native','[data-m6]',function(){
                        frappe.set_route('Form','Trade Action Item',root.jQuery(this).attr('data-id'));
                    });
                    if(['Resolved','Closed'].includes(frm.doc.status))return;
                    const send=async(method,args)=>{await request(method,{exception_name:id,...args},true);await frm.reload_doc();};
                    const ask=(fields,method,title)=>frappe.prompt(fields.map(f=>f.options==='User'?{...f,get_query:userQuery}:f),v=>send(method,v),title,'Lưu');
                    frm.add_custom_button('Phân công sự cố',()=>ask([
                        {fieldname:'assigned_to',fieldtype:'Link',options:'User',label:'Người phụ trách sự cố',reqd:1,default:frm.doc.assigned_to},
                        {fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý',reqd:1,default:frm.doc.due_date}
                    ],'assign_exception','Phân công sự cố'));
                    frm.add_custom_button('Chuyển cấp xử lý',()=>ask([
                        {fieldname:'escalated_to',fieldtype:'Link',options:'User',label:'Chuyển cấp tới'},
                        {fieldname:'reason',fieldtype:'Small Text',label:'Lý do'}
                    ],'escalate_exception','Chuyển cấp xử lý'));
                    frm.add_custom_button('Xác nhận xử lý',()=>ask([
                        {fieldname:'status',fieldtype:'Select',options:[{label:'Đã xử lý',value:'Resolved'},{label:'Đã đóng',value:'Closed'}],default:'Resolved',label:'Trạng thái'},
                        {fieldname:'resolution_notes',fieldtype:'Small Text',reqd:1,label:'Kết quả xử lý'}
                    ],'resolve_exception','Xác nhận xử lý'));
                    const addWork=(title)=>frappe.new_doc('Trade Action Item',{trade_case:cid,shipment_exception:id,action_title:title,department:frm.doc.department});
                    frm.add_custom_button('Giao công việc',()=>addWork(''));
                    if(frm.doc.exception_type==='Warehouse Discrepancy'){
                        for(const label of ['Trưởng kho','Phụ trách bảo hiểm']){
                            const title=label+': Xử lý chênh lệch nhập kho', existing=linked.find(a=>a.action===title);
                            frm.add_custom_button((existing?'Mở công việc: ':'Giao công việc: ')+label,()=>existing?frappe.set_route('Form','Trade Action Item',existing.id):addWork(title));
                        }
                        frm.dashboard.add_comment('Hoàn thành hai công việc không tự động đóng sự cố hoặc chấp thuận chênh lệch nhập kho.','orange');
                    }
                    if(frm.doc.rule_code==='RULE_07_COST_NOT_FINALIZED'){
                        frm.dashboard.add_comment('Chỉ xác nhận đã nhập kho khi PR đã duyệt có hiệu lực. Tiêu đề hoặc ghi chú cũ không thay thế việc xác minh PR và LCV.','orange');
                        frm.add_custom_button('Xác minh PR / LCV',async()=>{
                            const res=await frappe.call({method:'logistics_wizard.api.get_trade_case_overview_data',args:{case_id:cid}});
                            if(frm.doc.name!==id)return;
                            const steps=(res.message?.next_steps||[]).filter(a=>['purchase-receipt','cost-dashboard','landed-cost-voucher'].includes(a.id));
                            const dialog=new frappe.ui.Dialog({title:'Xử lý PR / LCV — '+cid,fields:[{fieldtype:'HTML',fieldname:'steps'}]});
                            dialog.fields_dict.steps.$wrapper.html(steps.map(a=>workflowButton(a.id,a.label)+(a.reason?'<p>'+esc(a.reason)+'</p>':'')).join(''));
                            dialog.fields_dict.steps.$wrapper.on('click','[data-workflow]',async function(){
                                const step=steps.find(a=>a.id===root.jQuery(this).attr('data-workflow'));
                                if(step?.blocked){frappe.msgprint(esc(step.reason));return;}
                                dialog.hide();await executeStep({currentCaseId:cid},step);
                            });dialog.show();
                        });
                    }
                }catch(e){frappe.msgprint(esc(e.message));}
            }
        });
    }
    root.LogisticsExceptionUI={request,load,renderExceptions,renderActions,renderNextSteps,executeStep,newAction};
})(window,frappe);
