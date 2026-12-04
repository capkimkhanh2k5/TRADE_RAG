// Actual M5 UI source executed with Desk/DOM doubles using Node built-ins only.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {execFileSync} = require('node:child_process');
const root = path.resolve(__dirname, '..');
const publicDir = 'apps/logistics_wizard/logistics_wizard/public/js/';
const source = fs.readFileSync(path.join(root, publicDir, 'warehouse_receiving.js'), 'utf8');
const PR = 'logistics_wizard.warehouse_engine.purchase_receipt.';
const tick = () => new Promise(resolve => setImmediate(resolve));
const summary = overrides => Object.assign({
    case_id: 'CASE', receipt_name: 'WH', has_receipt: true, trade_type: 'Import',
    receiving_status: 'COMPLETED', expected_qty: 10, received_qty: 10, damaged_qty: 0,
    accepted_qty: 10, missing_qty: 0, excess_qty: 0, container_seal_intact: true,
    inspection_completed: true, purchase_receipt: null, purchase_receipt_docstatus: null,
    purchase_receipt_verification: 'NOT_LINKED', stock_receipt_effective: false,
    permissions: {write: true, create_pr: true, link_pr: true, read_pr: false}
}, overrides);

class Element {
    constructor() { this.value = ''; this.properties = {}; }
    html(value) { this.value = value; return this; }
    prop(key, value) { this.properties[key] = value; return this; }
    closest() { return {length: 1}; }
    off() { return this; }
    on(event, selector, callback) { this.handler = callback; return this; }
}

function harness() {
    const calls = [], messages = [], alerts = [], routes = [], dialogs = [], properties = [];
    const timers = new Map();
    let sequence = 0;
    const frappe = {
        utils: {escape_html: value => String(value).replace(/&/g, '&amp;').replace(/</g, '&lt;')
            .replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;')},
        call(opts) { const xhr = {abort() { xhr.aborted = true; }}; calls.push({opts, xhr}); return xhr; },
        msgprint: x => messages.push(x), show_alert: x => alerts.push(x),
        set_route: (...args) => routes.push(args),
        ui: {Dialog: class {
            constructor(options) { this.options = options; this.button = new Element(); dialogs.push(this); }
            show() { this.visible = true; }
            hide() { this.visible = false; }
            get_primary_btn() { return this.button; }
        }}
    };
    const sandbox = {frappe, console,
        setTimeout(fn, ms) { timers.set(++sequence, {fn, ms}); return sequence; },
        clearTimeout(id) { timers.delete(id); }};
    sandbox.window = sandbox;
    vm.runInNewContext(source, sandbox, {filename: 'worktree/warehouse_receiving.js'});
    const buttons = new Map();
    const panel = new Element();
    const frm = {doc: {name: 'WH', trade_case: 'CASE', remarks: 'Existing note'},
        is_new: () => false, is_dirty: () => false,
        set_df_property(...args) { properties.push(args); },
        remove_custom_button(label) { buttons.delete(label); },
        add_custom_button(label, action) { const b = new Element(); b.action = action; buttons.set(label, b); return b; },
        dashboard: {add_section: () => panel},
        async reload_doc() { frm.reloads = (frm.reloads || 0) + 1; }
    };
    const h = {ui: sandbox.LogisticsWarehouseUI, frm, calls, messages, alerts, routes, dialogs, buttons, timers, panel, properties};
    h.reply = data => { assert.ok(calls.length, 'expected a pending API call'); calls.shift().opts.callback({message: data}); };
    h.ready = async data => { const p = h.ui.refresh(frm); h.reply(data || summary()); await p; };
    h.action = label => { assert.ok(buttons.has(label), 'button: ' + label); return buttons.get(label).action(); };
    h.finishWrite = async (operation, result, fresh) => { h.reply(result); await tick(); h.reply(fresh || summary()); await operation; };
    return h;
}

test('NOT_LINKED shows separate inspection and stock receipt proof, no automatic write', async () => {
    const h = harness(); await h.ready();
    assert.match(h.panel.value, /Chưa liên kết PR/);
    assert.match(h.panel.value, /kiểm đếm nhưng PR chưa/);
    assert.equal(h.frm.reloads, undefined); assert.equal(h.calls.length, 0);
    assert.ok(!h.buttons.has('Đồng bộ từ PR'));
});

test('creates Draft by user click, POST only, reloads then shows actual PR', async () => {
    const h = harness(); await h.ready();
    const p = h.action('Tạo / tìm PR Draft');
    assert.equal(h.calls[0].opts.method, PR + 'create_purchase_receipt_draft');
    assert.equal(h.calls[0].opts.type, 'POST');
    await h.finishWrite(p, {success: true, purchase_receipt: 'PR-REAL', reused: false}, summary({
        purchase_receipt: 'PR-REAL', purchase_receipt_docstatus: 0, purchase_receipt_verification: 'DRAFT',
        permissions: {write: true, create_pr: true, link_pr: true, read_pr: true}}));
    assert.match(h.alerts[0].message, /Đã tạo PR Draft: PR-REAL/);
    assert.match(h.panel.value, /PR-REAL/); assert.equal(h.frm.reloads, 1);
});

test('reused PR is described as existing rather than newly created', async () => {
    const h = harness(); await h.ready();
    const p = h.action('Tạo / tìm PR Draft');
    await h.finishWrite(p, {success: true, purchase_receipt: 'PR-OLD', reused: true});
    assert.match(h.alerts[0].message, /PR hiện hữu/); assert.doesNotMatch(h.alerts[0].message, /Đã tạo/);
});

test('selection_required opens blank selection and never auto-links first candidate', async () => {
    const h = harness(); await h.ready();
    const p = h.action('Tạo / tìm PR Draft');
    h.reply({success: false, selection_required: true, candidates: ['PR2', 'PR1']}); await p;
    const d = h.dialogs[0]; assert.equal(d.options.fields[0].default, '');
    assert.equal(d.options.fields[0].options[0], '');
    assert.equal(h.calls.length, 0); assert.equal(h.alerts.length, 0);
    d.options.primary_action({purchase_receipt: ''}); assert.equal(h.calls.length, 0);
    const chosen = d.options.primary_action({purchase_receipt: 'PR1'});
    assert.equal(h.calls[0].opts.args.purchase_receipt, 'PR1');
    assert.equal(h.frm.doc.purchase_receipt, undefined);
    await h.finishWrite(chosen, {success: true, purchase_receipt: 'PR1'});
});

test('manual Link uses standard permission-aware Desk Link dialog and API, not set_value', async () => {
    const h = harness(); await h.ready();
    h.action('Liên kết PR có sẵn');
    const d = h.dialogs[0]; assert.equal(d.options.fields[0].fieldtype, 'Link');
    const p = d.options.primary_action({purchase_receipt: 'PR-SELECTED'});
    assert.equal(h.calls[0].opts.method, PR + 'link_purchase_receipt');
    await h.finishWrite(p, {success: true, purchase_receipt: 'PR-SELECTED'});
});

test('no permission means no create/link/open/sync action and no raw PR name', async () => {
    const h = harness(); await h.ready(summary({purchase_receipt: null, purchase_receipt_verification: 'UNVERIFIED',
        permissions: {write: false, create_pr: false, link_pr: false, read_pr: false}}));
    assert.deepEqual([...h.buttons.keys()], ['Làm mới xác minh']);
    assert.ok(h.properties.some(x => x[0] === 'purchase_receipt' && x[1] === 'hidden' && x[2] === 1));
    const html = h.ui.renderSummary(summary({purchase_receipt: 'SECRET-PR', permissions: {read_pr: false}}));
    assert.doesNotMatch(html, /SECRET-PR/);
});

test('all five verification states are distinct; only verified Submitted exposes sync', async () => {
    const labels = new Set();
    for (const status of ['NOT_LINKED', 'DRAFT', 'VERIFIED_SUBMITTED', 'CANCELLED', 'UNVERIFIED']) {
        const h = harness(); const verified = status === 'VERIFIED_SUBMITTED';
        await h.ready(summary({purchase_receipt: 'PR', purchase_receipt_verification: status,
            purchase_receipt_docstatus: verified ? 1 : status === 'DRAFT' ? 0 : status === 'CANCELLED' ? 2 : null,
            stock_receipt_effective: verified, permissions: {write: true, read_pr: true}}));
        assert.equal(h.buttons.has('Đồng bộ từ PR'), verified);
        labels.add(h.panel.value);
    }
    assert.equal(labels.size, 5);
});

test('open PR and rendered document links use standard Frappe routing', async () => {
    const h = harness(); await h.ready(summary({purchase_receipt: 'PR/A', permissions: {read_pr: true}}));
    h.action('Mở Purchase Receipt'); assert.deepEqual(h.routes[0], ['Form', 'Purchase Receipt', 'PR/A']);
    let prevented = false;
    h.panel.handler.call({getAttribute: key => key === 'data-m5-doctype' ? 'Trade Warehouse Receipt' : 'WH'}, {preventDefault() { prevented = true; }});
    assert.equal(prevented, true); assert.deepEqual(h.routes[1], ['Form', 'Trade Warehouse Receipt', 'WH']);
});

test('Export keeps count action but exposes no import PR mutations', async () => {
    const h = harness(); await h.ready(summary({trade_type: 'Export'}));
    assert.ok(h.buttons.has('Kiểm đếm hàng'));
    assert.ok(!h.buttons.has('Tạo / tìm PR Draft')); assert.ok(!h.buttons.has('Liên kết PR có sẵn'));
});

test('in-flight write disables actions and repeated click makes only one request', async () => {
    const h = harness(); await h.ready();
    const action = h.buttons.get('Tạo / tìm PR Draft').action;
    const p = action(); await action();
    assert.equal(h.calls.length, 1);
    assert.ok(h.buttons.get('Tạo / tìm PR Draft').properties.disabled);
    await h.finishWrite(p, {success: true, purchase_receipt: 'PR'});
    assert.equal(h.frm._m5Warehouse.busy, false);
});

test('server refusal is escaped, never successful, and dialog retry requires read refresh', async () => {
    const h = harness(); await h.ready();
    const action = h.buttons.get('Tạo / tìm PR Draft').action;
    const p = action(); h.reply({success: false, error: '<img src=x>Permission denied'}); await p;
    assert.equal(h.alerts.length, 0); assert.equal(h.frm.reloads, undefined);
    assert.match(h.messages[0].message, /&lt;img/);
    await action(); assert.equal(h.calls.length, 0);
    assert.match(h.messages[1].message, /làm mới xác minh/i);
});

test('transport error resets state and never writes an optimistic PR Link', async () => {
    const h = harness(); await h.ready();
    const p = h.action('Tạo / tìm PR Draft'); h.calls.shift().opts.error(); await p;
    assert.equal(h.alerts.length, 0); assert.equal(h.frm.doc.purchase_receipt, undefined);
    assert.equal(h.frm._m5Warehouse.summary, null);
});

test('inspection validation can be corrected in the same dialog after a fresh permission read', async () => {
    const h = harness(); await h.ready();
    h.action('Kiểm đếm hàng'); const d = h.dialogs[0];
    const first = d.options.primary_action({received_qty:5,damaged_qty:6,count_confirmed:1});
    const rejected=h.calls.shift();rejected.xhr.status=417;
    rejected.opts.error({exc_type:'ValidationError',exception:'frappe.exceptions.ValidationError: damaged cannot exceed received'});
    await tick();
    assert.equal(h.calls[0]?.opts.type,'GET','revalidate current permissions/state before retry');
    h.reply(summary()); await first;
    assert.ok(h.frm._m5Warehouse.summary); assert.ok(h.buttons.has('Kiểm đếm hàng'));
    assert.equal(d.visible,true);
    const retry = d.options.primary_action({received_qty:5,damaged_qty:2,count_confirmed:1});
    assert.equal(h.calls[0].opts.args.damaged_qty,2);
    await h.finishWrite(retry,{success:true},summary({received_qty:5,damaged_qty:2}));
    assert.equal(h.alerts.length,1);
});

test('permission and concurrency errors never preserve a retryable inspection snapshot', async () => {
    for (const error of [{status:403,responseJSON:{exc_type:'PermissionError'}},
        {status:417,responseJSON:{exc_type:'ValidationError',exception:'Warehouse record changed concurrently; refresh verification and retry the operation.'}}]) {
        const h=harness();await h.ready();h.action('Kiểm đếm hàng');
        const p=h.dialogs[0].options.primary_action({received_qty:5,damaged_qty:2,count_confirmed:1});
        h.calls.shift().opts.error(error);await p;
        assert.equal(h.frm._m5Warehouse.summary,null);assert.equal(h.calls.length,0);
    }
});

test('write timeout remains uncertain; late success callback cannot claim success', async () => {
    const h = harness(); await h.ready();
    const p = h.action('Tạo / tìm PR Draft'); const pending = h.calls.shift();
    [...h.timers.values()].find(t => t.ms === 30000).fn(); await p;
    assert.equal(pending.xhr.aborted, true); assert.match(h.messages[0].message, /Chưa biết kết quả ghi/);
    pending.opts.callback({message: {success: true, purchase_receipt: 'LATE'}}); await tick();
    assert.equal(h.alerts.length, 0); assert.equal(h.frm.reloads, undefined);
});

test('malformed and missing success responses produce no success toast', async () => {
    for (const response of [null, [], 'invalid', {}, {success: true}, {success: true, purchase_receipt: 123}]) {
        const h = harness(); await h.ready(); const p = h.action('Tạo / tìm PR Draft');
        h.reply(response); await p; assert.equal(h.alerts.length, 0); assert.equal(h.frm.reloads, undefined);
    }
});

test('sync requires declared UOM and shows rejected/damaged/mixed-unit limitations', async () => {
    const h = harness(); await h.ready(summary({purchase_receipt: 'PR', purchase_receipt_docstatus: 1,
        purchase_receipt_verification: 'VERIFIED_SUBMITTED', stock_receipt_effective: true,
        permissions: {write: true, read_pr: true}}));
    h.action('Đồng bộ từ PR'); const d = h.dialogs[0];
    assert.match(d.options.fields[0].options, /Mixed UOM, rejected quantity hoặc damaged/);
    assert.equal(d.options.fields[1].reqd, 1);
    const p = d.options.primary_action({quantity_uom: 'Nos'});
    assert.equal(h.calls[0].opts.method, PR + 'sync_warehouse_inspection_from_purchase_receipt');
    assert.equal(h.calls[0].opts.args.quantity_uom, 'Nos');
    await h.finishWrite(p, {success: true, received_qty: 10, source_purchase_receipt: 'PR'});
    assert.equal(h.alerts.length, 1);
});

test('sync refusal preserves backend authority and suggests manual inspection', async () => {
    const h = harness(); await h.ready(summary({purchase_receipt: 'PR', purchase_receipt_docstatus: 1,
        purchase_receipt_verification: 'VERIFIED_SUBMITTED', stock_receipt_effective: true,
        permissions: {write: true, read_pr: true}}));
    h.action('Đồng bộ từ PR'); const p = h.dialogs[0].options.primary_action({quantity_uom: 'Kg'});
    h.reply({success: false, error: 'Mixed stock UOM; kiểm đếm thủ công.'}); await p;
    assert.match(h.messages[0].message, /thủ công/); assert.equal(h.alerts.length, 0);
});

test('uncounted differs from counted zero and numbers are taken from server', () => {
    const h = harness();
    assert.match(h.ui.renderSummary(summary({received_qty: null, accepted_qty: null})), /Chưa kiểm đếm/);
    const html = h.ui.renderSummary(summary({received_qty: 0, accepted_qty: 0}));
    assert.doesNotMatch(html, /Chưa kiểm đếm/); assert.match(html, /10 \/ 0/);
    assert.match(h.ui.renderSummary(summary({accepted_qty: 123.456})), /123\.456/);
});

test('inspection dialog pre-fills saved data but requires explicit count intent, including zero', async () => {
    const h = harness(); await h.ready(summary({received_qty: null}));
    h.action('Kiểm đếm hàng'); const d = h.dialogs[0];
    assert.equal(d.options.fields[0].default, undefined);
    assert.equal(d.options.fields.find(f => f.fieldname === 'count_confirmed').default, 0);
    d.options.primary_action({received_qty: 0}); assert.equal(h.calls.length, 0);
    const p = d.options.primary_action({received_qty: 0, damaged_qty: 0, count_confirmed: 1, finalize_if_clean: 0});
    assert.equal(h.calls[0].opts.args.received_qty, 0); assert.equal(h.calls[0].opts.args.user, undefined);
    await h.finishWrite(p, {success: true, received_qty: 0});
});

test('unsaved or dirty form cannot create PR; no automatic save', async () => {
    const h = harness(); await h.ready(); const action = h.buttons.get('Tạo / tìm PR Draft').action;
    h.frm.is_dirty = () => true; await action(); assert.equal(h.calls.length, 0);
    assert.match(h.messages[0].message, /Save/);
    await h.ui.refresh(h.frm); assert.equal(h.calls.length, 0);
    assert.deepEqual([...h.buttons.keys()], ['Làm mới xác minh']);
});

test('refresh and return to form only read true PR status and clear cancelled sync action', async () => {
    const h = harness(); await h.ready(summary({purchase_receipt: 'PR', purchase_receipt_docstatus: 1,
        purchase_receipt_verification: 'VERIFIED_SUBMITTED', stock_receipt_effective: true,
        permissions: {write: true, read_pr: true}}));
    const p = h.action('Làm mới xác minh'); assert.equal(h.calls[0].opts.type, 'GET');
    h.reply(summary({purchase_receipt: 'PR', purchase_receipt_docstatus: 2, purchase_receipt_verification: 'CANCELLED', permissions: {read_pr: true}})); await p;
    assert.ok(!h.buttons.has('Đồng bộ từ PR')); assert.match(h.panel.value, /Cancelled/);
    assert.equal(h.frm.reloads, undefined);
});

test('overview reads its own secure summary and labels latest receipt scope', async () => {
    const h = harness(); const rendered = [];
    const p = h.ui.loadOverview('CASE', {isCurrent: () => true, render: (...args) => rendered.push(args)});
    assert.match(h.calls[0].opts.method, /get_case_warehouse_status$/);
    assert.equal(h.calls[0].opts.type, 'GET'); h.reply(summary()); await p;
    assert.match(rendered[0][0], /không phải tổng mọi đợt/);
    assert.match(rendered[0][0], /không chứng minh từng PO Item/);
});

test('stale overview response and stale form response do not replace current view', async () => {
    const h = harness(); let current = true; const rendered = [];
    const p = h.ui.loadOverview('CASE', {isCurrent: () => current, render: x => rendered.push(x)});
    current = false; h.reply(summary()); await p; assert.equal(rendered.length, 0);
    const f = h.ui.refresh(h.frm); h.frm.doc.name = 'WH2'; h.reply(summary()); await f;
    assert.ok(!h.buttons.has('Tạo / tìm PR Draft'));
});

test('summary error or wrong receipt fails closed and never renders demo state', async () => {
    const h = harness(); const p = h.ui.refresh(h.frm); h.reply(summary({receipt_name: 'OTHER'})); await p;
    assert.equal(h.frm._m5Warehouse.summary, null); assert.match(h.panel.value, /Không dùng dữ liệu cũ/);
    const rendered = []; const o = h.ui.loadOverview('CASE', {isCurrent: () => true, render: x => rendered.push(x)});
    h.calls.shift().opts.error(); await o; assert.match(rendered[0], /không dùng dữ liệu demo/);
});

test('renderer escapes discrepancy and all document labels', () => {
    const h = harness(); const html = h.ui.renderSummary(summary({warehouse: '<img src=x>',
        discrepancy_alert: true, discrepancy_details: '<script>bad()</script>'}));
    assert.doesNotMatch(html, /<script>|<img/); assert.match(html, /&lt;script/);
});

test('inconsistent stock proof is rejected instead of displaying a fake effective receipt', async () => {
    const h = harness();
    const p = h.ui.refresh(h.frm);
    h.reply(summary({purchase_receipt_verification: 'CANCELLED', purchase_receipt_docstatus: 2, stock_receipt_effective: true}));
    await p; assert.equal(h.frm._m5Warehouse.summary, null);
    assert.match(h.panel.value, /Không xác minh được/);
});

test('DocType adapter registers native form events, read-only count/Link fields and no write on load', async () => {
    const events = [];
    const properties = [];
    const timers = new Map();
    let reads = 0;
    const sandbox = {window: {LogisticsWarehouseUI: {async refresh() { reads++; }}},
        setTimeout(fn) { timers.set(1, fn); return 1; }, clearTimeout(id) { timers.delete(id); },
        frappe: {ui: {form: {on: (...args) => events.push(args)}}, require: async () => {}, msgprint() {}}};
    vm.runInNewContext(fs.readFileSync(path.join(root, 'apps/logistics_wizard/logistics_wizard/doctype/trade_warehouse_receipt/trade_warehouse_receipt.js'), 'utf8'), sandbox);
    assert.equal(events[0][0], 'Trade Warehouse Receipt');
    const frm = {set_df_property: (...args) => properties.push(args)};
    events[0][1].setup(frm); await events[0][1].refresh(frm);
    assert.ok(properties.some(p => p[0] === 'purchase_receipt' && p[1] === 'read_only' && p[2] === 1));
    assert.ok(properties.some(p => p[0] === 'inspected_by' && p[1] === 'read_only' && p[2] === 1));
    assert.equal(reads, 1); assert.equal(timers.size, 0);
});

test('summary failure after confirmed write does not invent a displayed PR or auto-retry write', async () => {
    const h = harness(); await h.ready(); const p = h.action('Tạo / tìm PR Draft');
    h.reply({success: true, purchase_receipt: 'PR'}); await tick();
    h.calls.shift().opts.error(); await p;
    assert.equal(h.alerts.length, 0); assert.match(h.messages[0].message, /đã xác nhận thao tác/);
    assert.equal(h.frm._m5Warehouse.summary, null); assert.equal(h.calls.length, 0);
});

test('Warehouse block identical; changes outside approved M4/M5/M6 regions are preserved', () => {
    const block = /        \/\/ 8\. Warehouse Readiness[\s\S]*?(?=        \/\/ 9\. Top Open Exceptions)/;
    const blocks = [];
    for (const name of ['unified_logistics_hub.js', 'unified_logistics_hub.bundle.js']) {
        const relative = publicDir + name;
        const current = fs.readFileSync(path.join(root, relative), 'utf8').replace(/\r\n/g, '\n')
            .replace('<span>Nh\\u1eadp kh\\u1ea9u</span><small>(Landed Cost)</small>', 'Nh\\u1eadp kh\\u1ea9u (Landed Cost)')
            .replace('<span>Xu\\u1ea5t kh\\u1ea9u</span><small>(Export Margin)</small>', 'Xu\\u1ea5t kh\\u1ea9u (Export Margin)');
        const baseline = execFileSync('git', ['show', 'HEAD:' + relative], {cwd: root, encoding: 'utf8'}).replace(/\r\n/g, '\n');
        assert.ok(current.match(block)); blocks.push(current.match(block)[0]);
        const m4Class=/class EmbeddedTradeCostDashboardController[\s\S]*?(?=class EmbeddedLogisticsAICopilot)/;
        const m4Cost=/        \/\/ 7\. Cost Summary[\s\S]*?(?=        \/\/ 8\. Warehouse Readiness)/;
        const m4Add=/        (?:\$\(document\)|\$root)[^\n]*'#btn-add-cost'[\s\S]*?(?=        (?:(?:\$\(document\)|\$root)[^\n]*'#btn-create-exception'|\/\/ M6 controls))/;
        const m6Events=/        (?:(?:\$\(document\)|\$root)[^\n]*'#btn-create-exception'|\/\/ M6 controls)[\s\S]*?(?=\n    }\n\n    attempt_close_case)/;
        const m6Render=/        \/\/ 9\. Top Open Exceptions[\s\S]*?(?=        \/\/ 11\. Related ERP Documents)/;
        const gateActions=/    attempt_close_case\(\)[\s\S]*?(?=    render\(data\))/;
        const gateRender=/        \/\/ 14\. Quick Actions & Stage Gate[\s\S]*?(?=\n    }\n})/;
        const costMarkup=/<!-- TAB 3: TRADE COST[\s\S]*?(?=<!-- TAB 4:)/;
        const strip=s=>s.replace(costMarkup,'').replace(m4Add,'').replace(m6Events,'').replace(gateActions,'').replace(gateRender,'').replace(m4Cost,'').replace(block,'').replace(m6Render,'').replace(m4Class,'');
        assert.equal(strip(current), strip(baseline));
        assert.match(blocks.at(-1), /get_case_warehouse_status|loadOverview/);
        assert.doesNotMatch(blocks.at(-1), /data\.warehouse_readiness/);
    }
    assert.equal(blocks[0], blocks[1]);
});

test('compact summary keeps quantities and PR proof, with details collapsed and linked PR reuse label',async()=>{
 const h=harness();await h.ready(summary({purchase_receipt:'PR',purchase_receipt_docstatus:0,purchase_receipt_verification:'DRAFT'}));
 assert.ok(h.buttons.has('Kiểm tra / dùng lại PR đang liên kết'));assert.ok(!h.buttons.has('Tạo / tìm PR Draft'));
 assert.match(h.panel.value,/<details class="m5-receiving-details">/);assert.doesNotMatch(h.panel.value,/<details[^>]+open/);assert.match(h.panel.value,/10 \/ 10/);assert.match(h.panel.value,/chưa có hiệu lực/);
 const unknown=h.ui.renderSummary(summary({container_seal_intact:null}));assert.match(unknown,/Chưa xác định/);
});
