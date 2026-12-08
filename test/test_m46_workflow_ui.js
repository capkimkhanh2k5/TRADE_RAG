const {test}=require('node:test');
const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const app=process.env.M46_APP || require('node:path').resolve(__dirname,'../apps/logistics_wizard/logistics_wizard');
function context(){
    const routes=[],creates=[],nodes=new Map();
    const jq=s=>{
        if(typeof s==='object' && s?.find)return s;
        const key=String(s);
        if(!nodes.has(key))nodes.set(key,{length:0,find:jq,removeClass(){return this;},removeAttr(){return this;},addClass(){return this;},
            off(){return this;},on(){return this;},remove(){return this;},after(){return this;},text(v){this.value=v;return this;},html(v){this.htmlValue=v;return this;},
            siblings(v){return jq(key+' '+v);},closest(){return this;},parent(){return this;},toggle(v){this.visible=v;return this;},
            hide(){this.visible=false;return this;},show(){this.visible=true;return this;},empty(){return this;},prop(){return this;},filter(){return this;}});
        return nodes.get(key);
    };
    const frappe={utils:{escape_html:v=>String(v).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;'),get_query_params:()=>({})},
        set_route:async(...v)=>routes.push(v),new_doc:async(...v)=>creates.push(v),require:async()=>{}};
    const window={jQuery:jq};
    const c=vm.createContext({window,frappe,$:jq,document:{},console,Intl,__:v=>v,setTimeout,clearTimeout});
    vm.runInContext(fs.readFileSync(app+'/public/js/exception_operations.js','utf8'),c);
    return {c,window,frappe,jq,nodes,routes,creates,ui:window.LogisticsExceptionUI};
}
test('M5-M6: existing completed Actions remain linked with distinct ownership and clear incident controls',()=>{
    const h=context();
    const html=h.ui.renderExceptions({health:{status:'Attention',reasons:[]},items:[{id:'EXC',severity:'HIGH',title:'Discrepancy',owner:'Incident lead',department:'Warehouse',status:'Open',can_write:true,
        responsibilities:[{label:'Trưởng kho',action_title:'Trưởng kho: Xử lý chênh lệch nhập kho'},{label:'Phụ trách bảo hiểm',action_title:'Phụ trách bảo hiểm: Xử lý chênh lệch nhập kho'}]}]},[
        {id:'TASK-EXISTING',shipment_exception:'EXC',action:'Trưởng kho: Xử lý chênh lệch nhập kho',owner:'Warehouse worker',date:'2026-12-05',status:'Completed',department:'Warehouse'}]);
    for(const text of ['Phụ trách:</strong> Incident lead','Thực hiện: Warehouse worker','Hoàn thành','2026-12-05','TASK-EXISTING','Xem việc: Trưởng kho','Phân công sự cố','Chuyển cấp xử lý','Xác nhận xử lý','Giao công việc khác'])assert.ok(html.includes(text),text);
    assert.ok(!html.includes('Giao việc: Trưởng kho'));
});
test('M4: direct tab and URL navigation keep case_id, correct document links and Export layout',async()=>{
    const h=context();
    for(const file of ['unified_logistics_hub.js','unified_logistics_hub.bundle.js']){
        const source=fs.readFileSync(app+'/public/js/'+file,'utf8');
        const cls=source.slice(source.indexOf('class UnifiedLogisticsHub'),source.indexOf('function make_page_full_bleed'));
        const loads=[];const wrapper={trade_cost_dashboard:{load_data:id=>loads.push(id)}};
        const c=vm.createContext({$:h.jq,document:{},__:v=>v,setTimeout,frappe:h.frappe,make_page_full_bleed:()=>{}});
        vm.runInContext(cls+';globalThis.Hub=UnifiedLogisticsHub;',c);
        const hub=new c.Hub(wrapper);wrapper.unifiedHub=hub;wrapper.switch_to_tab=(tab,id)=>hub.switch_tab(tab,{case_id:id});
        hub.switch_tab('cost',{case_id:'IMP-2026-0003'});assert.equal(loads.pop(),'IMP-2026-0003');
        const start=source.indexOf('function show_logistics_hub_page');
        const end=source.indexOf('\n}\n',start)+3;vm.runInContext(source.slice(start,end),c);
        h.frappe.route_options={case_id:'IMP-2026-0003'};c.show_logistics_hub_page(wrapper,'trade-cost-dashboard');assert.equal(loads.pop(),'IMP-2026-0003');
        h.frappe.utils.get_query_params=()=>({case_id:'IMP-2026-0009'});c.show_logistics_hub_page(wrapper,'trade-cost-dashboard');assert.equal(loads.pop(),'IMP-2026-0009');
    }
    vm.runInContext(fs.readFileSync(app+'/public/js/cost_operations.js','utf8'),h.c);
    h.window.LogisticsCostUI.decorate({liveData:{success:true,trade_type:'Export',currency:'USD',export_profitability:{evidence_complete:false}}});
    assert.equal(h.nodes.get('#tcd-kpi-po-val .kpi-label').value,'Trị giá hợp đồng xuất khẩu');
    assert.equal(h.nodes.get('#tcd-allocation-tbody').visible,false);assert.equal(h.nodes.get('#tcd-lcv-card').visible,false);
});
test('M5: missing default quarantine warehouse opens a selector using the verified Case company',async()=>{
    const h=context();let config;
    h.frappe.ui={form:{on(){}},Dialog:class{constructor(options){config=options;}show(){}}};
    const source=fs.readFileSync(app+'/public/js/warehouse_receiving.js','utf8');
    // Expose only this private dialog to the harness; production exports stay unchanged.
    vm.runInContext(source.replace('root.LogisticsWarehouseUI = {','root.LogisticsWarehouseUI = {rejectedWarehouseDialog,'),h.c);
    h.frappe.call=({callback})=>callback({message:{success:false,rejected_warehouse_required:true,warehouse:'GOOD',rejected_qty:10}});
    const result=await h.window.LogisticsWarehouseUI.request('create_purchase_receipt_draft',{},true);
    const frm={doc:{name:'WH',trade_case:'CASE'},_m5Warehouse:{summary:{company:'VERIFIED-CASE-COMPANY'}}};
    assert.equal(frm.doc.company,undefined);
    h.window.LogisticsWarehouseUI.rejectedWarehouseDialog(frm,result);
    const filters=config.fields.find(f=>f.fieldname==='rejected_warehouse').get_query().filters;
    assert.equal(filters.company,'VERIFIED-CASE-COMPANY');
    assert.equal(filters.is_group,0);assert.equal(filters.disabled,0);
    frm._m5Warehouse.summary={};
    assert.throws(()=>h.window.LogisticsWarehouseUI.rejectedWarehouseDialog(frm,result),/xác định công ty/);
});
test('Happy path: exact document/new-form targets work without AI, blocked steps perform no mutation',async()=>{
    const h=context(),c={currentCaseId:'IMP-2026-0009'};
    await h.ui.executeStep(c,{case_id:c.currentCaseId,kind:'form',doctype:'Purchase Receipt',name:'MAT-PRE-2026-00008'});
    await h.ui.executeStep(c,{case_id:c.currentCaseId,kind:'form',doctype:'Landed Cost Voucher',name:'MAT-LCV-2026-00010'});
    assert.equal(JSON.stringify(h.routes),JSON.stringify([['Form','Purchase Receipt','MAT-PRE-2026-00008'],['Form','Landed Cost Voucher','MAT-LCV-2026-00010']]));
    await h.ui.executeStep(c,{case_id:c.currentCaseId,kind:'new',doctype:'Trade Cost Sheet',defaults:{trade_case:c.currentCaseId}});
    assert.equal(h.creates[0][1].trade_case,c.currentCaseId);
    const before=h.routes.length;
    await h.ui.executeStep(c,{case_id:c.currentCaseId,kind:'form',doctype:'Trade Warehouse Receipt',name:'TWHR',blocked:true});
    await h.ui.executeStep(c,{case_id:'OTHER',kind:'form',doctype:'Trade Warehouse Receipt',name:'OTHER'});
    assert.equal(h.routes.length,before);
});
test('M5: Closed PO keeps unreceived and physical quantities without requesting more deliveries',()=>{
    const h=context();h.frappe.ui={form:{on(){}}};
    vm.runInContext(fs.readFileSync(app+'/public/js/warehouse_receiving.js','utf8'),h.c);
    const receipt={has_receipt:true,expected_qty:1000,received_qty:985,missing_qty:15,damaged_qty:10,accepted_qty:975,
        po_status:'Closed',po_remaining_qty:0,po_unreceived_qty:15,stock_uom:'Nos',stock_receipt_effective:true,
        discrepancy_resolution:{po_status:'Closed',po_remaining_qty:0,po_unreceived_qty:15}};
    const html=h.window.LogisticsWarehouseUI.renderSummary(receipt);
    for(const text of ['PO đã đóng.</strong> Ghi nhận','15</strong> sản phẩm chưa nhập theo đơn đặt mua ban đầu; không còn nghĩa vụ giao bổ sung.',
        'Thiếu</div><div class="m5-qty-val">15','Hỏng</div><div class="m5-qty-val">10','Thực nhận</div><div class="m5-qty-val">985'])assert.ok(html.includes(text),text);
    assert.ok(!html.includes('Tiếp tục theo dõi giao bổ sung'));
    const nestedOnly={...receipt,po_unreceived_qty:undefined};
    assert.ok(h.window.LogisticsWarehouseUI.renderSummary(nestedOnly).includes('Ghi nhận <strong>15</strong>'));
    const unknown={...nestedOnly,discrepancy_resolution:{po_status:'Closed',po_remaining_qty:0}};
    const unknownHtml=h.window.LogisticsWarehouseUI.renderSummary(unknown);
    assert.ok(unknownHtml.includes('Ghi nhận <strong>Chưa xác minh</strong>'));
    assert.ok(!unknownHtml.includes('Ghi nhận <strong>0</strong>'));
    const open={...receipt,po_status:'To Receive and Bill',po_remaining_qty:15,
        discrepancy_resolution:{...receipt.discrepancy_resolution,po_status:'To Receive and Bill',po_remaining_qty:15}};
    assert.ok(h.window.LogisticsWarehouseUI.renderSummary(open).includes('Tiếp tục theo dõi giao bổ sung'));
});
test('M4-M6 AI UI: calls business_tasks.analyze (no chat session) and splits H3/H4 sections cleanly',async()=>{
    const h=context();const calls=[];
    h.frappe.call=async opts=>{calls.push(opts);return {message:{success:true,case_id:'IMP-2026-0009',business_analysis:{ai_available:false,analysis_id:'AID',actions:[]}}};};
    h.frappe.ui={Dialog:class{constructor(opts){this.fields_dict={analysis:{$wrapper:{html(v){this._h=v;},off(){return this;},on(){return this;}}}};this.opts=opts;}show(){}}};
    // Minimal jQuery DOM node parsing for structureAnswer in vm context
    const tagWrap=raw=>{
        const parts=[];const re=/<(h3|h4|p|div|ul|ol)[^>]*>[\s\S]*?<\/\1>/gi;let m;
        while((m=re.exec(raw))!==null){const tag=m[1].toUpperCase();const text=m[0].replace(/<[^>]+>/g,'');parts.push({tagName:tag,outerHTML:m[0],textContent:text});}
        return {contents(){return {each(fn){parts.forEach(p=>fn.call(p));}};},text(){return '';}};
    };
    const origJq=h.c.window.jQuery;
    h.c.window.jQuery=arg=>arg==='<div>' ? {html:raw=>tagWrap(raw)} : (arg?.tagName ? {text:()=>arg.textContent} : origJq(arg));
    vm.runInContext(fs.readFileSync(app+'/public/js/business_ai.js','utf8'),h.c);
    const sectioned=h.c.window.LogisticsBusinessAI.structureAnswer('<h3>Biến động chi phí</h3><p>Chi tiết 1</p><h4>Đề xuất phân bổ</h4><p>Chi tiết 2</p>');
    assert.ok(sectioned.includes('<div class="m46-ai-section-title">Biến động chi phí</div>'));
    assert.ok(sectioned.includes('<div class="m46-ai-section-title">Đề xuất phân bổ</div>'));
    await h.c.window.LogisticsBusinessAI.open('cost','IMP-2026-0009','TCS-0009');
    assert.equal(calls[0].method,'logistics_wizard.copilot_engine.business_tasks.analyze');
    assert.equal(calls[0].args.task,'cost');
});
