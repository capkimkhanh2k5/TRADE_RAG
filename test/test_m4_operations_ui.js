const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../apps/logistics_wizard/logistics_wizard/public/js/cost_operations.js'),'utf8');
function harness(){
    const calls=[],messages=[],elements=new Map();
    const jq=s=>{if(!elements.has(s))elements.set(s,{length:1,html(v){this.value=v;return this;},text(v){this.value=v;return this;},prop(k,v){this[k]=v;return this;},off(){return this;},on(){return this;},removeClass(){return this;},addClass(){return this;},show(){this.visible=true;return this;},hide(){this.visible=false;return this;},toggle(v){this.visible=v;return this;},empty(){this.value="";return this;},siblings(){return this;}});return elements.get(s);};
    const frappe={utils:{escape_html:s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;')},call:o=>calls.push(o),msgprint:m=>messages.push(m)};
    const window={jQuery:jq};vm.runInNewContext(source,{window,frappe});
    const c={liveData:{success:true,trade_type:'Import',cost_sheet_name:'SHEET',currency:'USD',allocation_rule:'By Quantity'},currentCaseId:'CASE',currentRule:'qty',load_data(){this.reloads=(this.reloads||0)+1;}};
    const reply={success:true,can_allocate:true,base_currency:'VND',precision:2,rule:'By Quantity',preview_token:'TOKEN',allocated_items:[{item_code:'A',row_id:'PR:ROW',receipt_document:'PR',qty:2,base_amount:100,allocated_charges:0.02,new_valuation_rate:50.01}]};
    return {ui:window.LogisticsCostUI,c,calls,messages,elements,reply};
}

test('native preview is wide, scroll-contained, labelled and preserves row trace/precision',()=>{
    const h=harness();let html,css,shown=false;
    // A separate Dialog double exercises the actual presentation function.
    const sourceText=source;const window={jQuery:()=>{}};
    const frappe={utils:{escape_html:s=>String(s)},ui:{Dialog:function(opts){assert.equal(opts.size,'extra-large');this.fields_dict={preview:{$wrapper:{html(v){html=v;}}}};this.$wrapper={find(){return {css(v){css=v;}};}};this.show=()=>shown=true;}}};
    vm.runInNewContext(sourceText,{window,frappe});
    window.LogisticsCostUI.showPreview({...h.reply,precision:3,allocated_items:[{...h.reply.allocated_items[0],allocated_charges:.025,purchase_order_item:'PO-ROW'}]});
    assert.equal(shown,true);assert.equal(css['max-width'],'1200px');assert.match(html,/overflow-x:auto/);assert.match(html,/<thead>/);assert.match(html,/Định danh dòng nguồn/);assert.match(html,/PO-ROW/);assert.match(html,/0[.,]025/);
});
test('preview uses the selected server rule and renders the server allocation without reallocation',async()=>{
    const h=harness();const p=h.ui.allocation(h.c);assert.equal(h.calls[0].type,'GET');assert.equal(h.calls[0].args.rule,'By Quantity');
    h.calls.shift().callback({message:h.reply});await p;
    assert.equal(h.c._m4Preview.preview_token,'TOKEN');assert.match(h.elements.get('#tcd-allocation-tbody').value,/0[.,]02/);
    assert.equal(h.elements.get('#tcd-btn-apply-lcv').disabled,false);
});
test('missing data refusal clears preview and cannot fabricate an equal/weight allocation',async()=>{
    const h=harness();const p=h.ui.allocation(h.c);h.calls.shift().error({responseJSON:{exception:'Missing volume data <unsafe>'}});await p;
    assert.equal(h.c._m4Preview,null);assert.match(h.elements.get('#tcd-allocation-tbody').value,/Missing volume data &lt;unsafe>/);
    assert.equal(h.elements.get('#tcd-btn-apply-lcv').disabled,true);
});
test('stale case response cannot replace a new case preview',async()=>{
    const h=harness();const p=h.ui.allocation(h.c);h.c.liveData={...h.c.liveData,cost_sheet_name:'OTHER'};
    h.calls.shift().callback({message:h.reply});await p;assert.equal(h.c._m4Preview,null);
});
test('apply posts the same token/rule once, never client goods or auto-submit, then rereads',async()=>{
    const h=harness();h.c._m4Preview={...h.reply,sheet:'SHEET'};const p=h.ui.apply(h.c);await h.ui.apply(h.c);
    assert.equal(h.calls.length,1);assert.equal(h.calls[0].type,'POST');assert.equal(h.calls[0].args.preview_token,'TOKEN');
    assert.equal(h.calls[0].args.rule,'By Quantity');assert.equal(h.calls[0].args.auto_submit,0);assert.equal(h.calls[0].args.items,undefined);
    h.calls.shift().callback({message:{success:true,lcv_name:'LCV',lcv_docstatus:0}});await p;
    assert.equal(h.c.reloads,1);assert.equal(h.c._m4Preview,null);assert.equal(h.c._m4Busy,false);
});
test('source identifiers and item labels are escaped',()=>{
    const h=harness();const p={...h.reply,allocated_items:[{...h.reply.allocated_items[0],item_code:'<script>',row_id:'<img>'}]};
    const html=h.ui.table(p);assert.doesNotMatch(html,/<script>|<img>/);assert.match(html,/&lt;script>/);
});

test('load uses saved rule and resets it when switching Case, never defaults to Weight',async()=>{
    const h=harness();h.c.currentRule='weight';h.c.liveData.allocation_rule='By Value';
    let p=h.ui.allocation(h.c);assert.equal(h.calls[0].args.rule,'By Value');h.calls.shift().callback({message:h.reply});await p;
    h.c.liveData={...h.c.liveData,cost_sheet_name:'OTHER',allocation_rule:'By Quantity'};
    p=h.ui.allocation(h.c);assert.equal(h.calls[0].args.rule,'By Quantity');h.calls.shift().callback({message:h.reply});await p;
    for(const name of ['unified_logistics_hub.js','unified_logistics_hub.bundle.js']){
        const hub=fs.readFileSync(path.join(__dirname,'../apps/logistics_wizard/logistics_wizard/public/js/'+name),'utf8');
        assert.doesNotMatch(hub.slice(hub.indexOf('class TradeCostDashboard')),/this.currentRule = 'weight'/);
    }
});

test('missing or invalid saved rule waits for explicit choice without requesting allocation',async()=>{
    for(const rule of [null,'Unknown Rule']){
        const h=harness();h.c.liveData.allocation_rule=rule;const pending=h.ui.allocation(h.c);
        assert.equal(h.calls.length,0);await pending;assert.equal(h.c._m4Preview,null);assert.match(h.elements.get('#tcd-allocation-tbody').value,/Chọn phương pháp/);
    }
});

test('explicit missing Weight/Volume remains refused with readable inline error and no popup',async()=>{
    for(const rule of ['weight','volume']){
        const h=harness();h.c._m4RuleData=h.c.liveData;h.c.currentRule=rule;
        const p=h.ui.allocation(h.c);const call=h.calls.shift();assert.equal(call.args.rule,rule==='weight'?'By Weight':'By Volume');assert.equal(call.silent,true);
        call.error({responseJSON:{exception:'frappe.exceptions.ValidationError: Missing positive '+rule+' allocation data for PR:ROW; no synthetic/equal fallback.'}});await p;
        assert.equal(h.c._m4Preview,null);assert.doesNotMatch(h.elements.get('#tcd-allocation-tbody').value,/ValidationError|frappe\.exceptions/);assert.match(h.elements.get('#tcd-allocation-tbody').value,/Chưa có/);
    }
});

test('Submitted and Export hide Draft action while Import missing evidence explains refusal',async()=>{
 const h=harness();h.c.liveData.lcv_docstatus=1;h.c.liveData.stock_cost_effective=true;
 const pending=h.ui.allocation(h.c);h.calls.shift().callback({message:h.reply});await pending;
 assert.equal(h.elements.get('#tcd-btn-apply-lcv').visible,false);assert.match(h.elements.get('#tcd-allocation-status').value,/đã duyệt và khớp/);
 await h.ui.apply(h.c);assert.equal(h.calls.length,0);
 h.c.liveData={success:true,trade_type:'Export'};await h.ui.allocation(h.c);
 assert.equal(h.elements.get('#tcd-btn-apply-lcv').visible,false);assert.match(h.elements.get('#tcd-allocation-status').value,/Không áp dụng/);
 h.c.liveData={success:true,trade_type:'Import'};await h.ui.allocation(h.c);
 assert.match(h.elements.get('#tcd-allocation-status').value,/Cần lưu Cost Sheet/);assert.equal(h.calls.length,0);
});
test('Export rich table uses only complete server evidence; neutral variance and stale state are clear',()=>{
 const h=harness();h.c.liveData={success:true,trade_type:'Export',currency:'VND',po_value:999999,variance_amount:0,export_profitability:{evidence_complete:false,evidence_message:'<missing>'}};
 h.ui.decorate(h.c);let box=h.elements.get('#tcd-export-profitability-box');assert.match(box.value,/&lt;missing>/);assert.doesNotMatch(box.value,/999999|Lợi nhuận thực tế/);assert.equal(h.elements.get('#tcd-lcv-card').visible,false);
 assert.match(h.elements.get('#tcd-variance-caption').value,/bằng dự toán/);
 h.c.liveData.export_profitability={evidence_complete:true,export_revenue:180000,export_cogs:100500,export_logistics_cost:500,export_net_profit:79000,export_net_margin_pct:43.89};
 h.ui.decorate(h.c);assert.match(box.value,/<table/);assert.equal((box.value.match(/<tr/g)||[]).length,4);assert.match(box.value,/43.89/);
 h.ui.empty(h.c,'Đang tải hồ sơ…');assert.equal(box.value,'');assert.equal(box.visible,false);assert.equal(h.elements.get('#tcd-btn-apply-lcv').disabled,true);
});
test('native audit preserves escaped errors, warnings and severity/details without raw JSON',()=>{
 const events=[],messages=[],calls=[],buttons=new Map();
 const frappe={utils:{escape_html:s=>String(s).replace(/</g,'&lt;')},ui:{form:{on:(dt,handlers)=>events.push([dt,handlers])}},call:o=>calls.push(o),msgprint:m=>messages.push(m)};
 vm.runInNewContext(fs.readFileSync('apps/logistics_wizard/logistics_wizard/doctype/trade_cost_sheet/trade_cost_sheet.js','utf8'),{frappe});
 const frm={doc:{trade_type:'Export',trade_case:'CASE'},is_new:()=>false,is_dirty:()=>false,toggle_display(){},add_custom_button:(label,cb)=>buttons.set(label,cb)};
 events[0][1].refresh(frm);buttons.get('Kiểm toán')();calls[0].callback({message:{passed:false,errors:['<unsafe>'],warnings:['Review invoice'],anomalies:[{severity:'CRITICAL',details:'<source>'}]}});
 assert.equal(messages[0].indicator,'red');assert.match(messages[0].message,/CRITICAL — &lt;source>/);assert.match(messages[0].message,/&lt;unsafe>/);assert.doesNotMatch(messages[0].message,/<pre>|<unsafe>|<source>/);
});

test('late LCV write result after Case switch does not reload old Case or show stale success',async()=>{
 const h=harness();h.c._m4Preview={...h.reply,sheet:'SHEET'};const pending=h.ui.apply(h.c);
 const write=h.calls.shift();h.c.liveData={...h.c.liveData,cost_sheet_name:'OTHER'};h.c.currentCaseId='OTHER_CASE';h.c._m4Preview=null;
 write.callback({message:{success:true,lcv_name:'OLD-LCV',lcv_docstatus:0}});await pending;
 assert.equal(h.c.reloads,undefined);assert.equal(h.messages.length,0);assert.equal(h.c._m4Busy,false);
 assert.equal(h.calls[0].method,'logistics_wizard.costing_engine.api.preview_allocation');assert.equal(h.calls[0].args.cost_sheet_name,'OTHER');
 h.calls.shift().callback({message:h.reply});await new Promise(setImmediate);
});
