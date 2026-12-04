const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const source = fs.readFileSync(path.join(root, 'apps/logistics_wizard/logistics_wizard/public/js/warehouse_receiving.js'), 'utf8');
const tick = () => new Promise(resolve => setImmediate(resolve));

function duplicateButtonDesk() {
    const calls = [], actions = new Map(), dialogs = [], alerts = [];
    let attached = true, shown = 0;
    const panel = {html() {return this;}, closest() {return {length:attached ? 1 : 0};}, off() {return this;}, on() {return this;}};
    const frappe = {utils:{escape_html:String},call(opts) {calls.push(opts);return {};},msgprint() {},show_alert(x) {alerts.push(x);},
        ui:{Dialog:class {constructor(options) {this.options=options;dialogs.push(this);}show() {}hide() {}get_primary_btn() {return {prop() {}};}}}};
    const sandbox={window:{},frappe,setTimeout,clearTimeout};
    vm.runInNewContext(source,sandbox);
    const frm={doc:{name:'WH',trade_case:'CASE'},is_new:()=>false,is_dirty:()=>false,
        set_df_property() {},remove_custom_button() {},
        // Frappe Page.add_inner_button can return undefined for an existing item.
        add_custom_button(label,action) {actions.set(label,action);return undefined;},
        dashboard:{add_section() {attached=true;return panel;},show() {shown++;},reset() {attached=false;}},async reload_doc() {}};
    const summary={case_id:'CASE',receipt_name:'WH',has_receipt:true,trade_type:'Import',receiving_status:'INSPECTING',
        expected_qty:10,received_qty:10,damaged_qty:0,accepted_qty:10,missing_qty:0,excess_qty:0,
        purchase_receipt_verification:'NOT_LINKED',purchase_receipt_docstatus:null,stock_receipt_effective:false,
        permissions:{write:true,create_pr:true,link_pr:true,read_pr:false}};
    return {ui:sandbox.window.LogisticsWarehouseUI,frm,calls,actions,dialogs,alerts,summary,
        panelAttached:()=>attached,shown:()=>shown};
}

test('refresh tolerates Frappe v16 undefined return for existing custom buttons',async()=>{
    const h=duplicateButtonDesk();const p=h.ui.refresh(h.frm);
    assert.equal(h.calls.length,1);h.calls.shift().callback({message:h.summary});
    assert.ok(await p);assert.ok(h.actions.has('Kiểm đếm hàng'));
});

test('inspection still sends request and clears busy when native button has no handle',async()=>{
    const h=duplicateButtonDesk();let p=h.ui.refresh(h.frm);h.calls.shift().callback({message:h.summary});await p;
    h.actions.get('Kiểm đếm hàng')();
    const writing=h.dialogs[0].options.primary_action({received_qty:10,damaged_qty:0,count_confirmed:1,finalize_if_clean:0});
    assert.equal(h.calls.length,1);assert.equal(h.frm._m5Warehouse.busy,true);
    h.calls.shift().callback({message:{success:true,name:'WH'}});await tick();
    h.calls.shift().callback({message:h.summary});await writing;
    assert.equal(h.frm._m5Warehouse.busy,false);assert.equal(h.alerts.length,1);
});

test('native form refresh overlapping post-save verification shares the pending read',async()=>{
    const h=duplicateButtonDesk();let p=h.ui.refresh(h.frm);h.calls.shift().callback({message:h.summary});await p;
    h.actions.get('Kiểm đếm hàng')();
    const writing=h.dialogs[0].options.primary_action({received_qty:10,damaged_qty:0,count_confirmed:1});
    h.calls.shift().callback({message:{success:true,name:'WH'}});await tick();
    // reload_doc starts the native refresh without awaiting its async handlers.
    const nativeRefresh=h.ui.refresh(h.frm);
    h.frm.dashboard.reset();
    const shownBefore=h.shown();
    const reads=h.calls.splice(0);
    reads.forEach(call=>call.callback({message:h.summary}));
    await Promise.all([writing,nativeRefresh]);
    assert.equal(h.alerts.length,1,'confirmed write must not be reported as a failed reread');
    assert.equal(reads.length,1,'coalesce only overlapping reads during this mutation');
    assert.equal(h.frm._m5Warehouse.busy,false);
    assert.equal(h.panelAttached(),true,'reattach after native dashboard reset');
    assert.ok(h.shown()>shownBefore,'show the dashboard after native refresh hides it');
});
