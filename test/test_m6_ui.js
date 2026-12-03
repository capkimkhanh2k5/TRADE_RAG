const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
function harness(){
 const calls=[],nodes=new Map(),prompts=[],messages=[];
 const jq=s=>{if(typeof s==='object')return s;if(!nodes.has(s))nodes.set(s,{html(v){this.htmlValue=v;return this;},text(v){this.textValue=v;return this;},off(){this.event=null;return this;},on(...a){this.event=a.at(-1);return this;}});return nodes.get(s);};
 const frappe={utils:{escape_html:s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;')},call:o=>calls.push(o),prompt:(f,cb)=>prompts.push({f,cb}),msgprint:m=>messages.push(m),set_route(){}};
 const window={jQuery:jq};vm.runInNewContext(fs.readFileSync('apps/logistics_wizard/logistics_wizard/public/js/exception_operations.js','utf8'),{window,frappe});
 const c={currentCaseId:'CASE',_m6Ticket:1,$el:jq,load_case(){this.reloads=(this.reloads||0)+1;}};
 return {ui:window.LogisticsExceptionUI,c,calls,nodes,prompts,messages,reply(){calls.shift().callback({message:{total_open:0,overdue:0,items:[]}});calls.shift().callback({message:[]});}};
}
test('M6 reads both permission-checked endpoints and escapes all business labels',async()=>{
 const h=harness(),p=h.ui.load(h.c,'CASE',1);assert.equal(h.calls.length,2);assert.ok(h.calls.every(c=>c.type==='GET'));h.reply();await p;
 const html=h.ui.renderExceptions({health:{status:'Attention',reasons:['<x> missing source']},items:[{id:'<img>',title:'<script>bad</script>',severity:'CRITICAL',owner:'<x>',can_write:true}]});
 assert.doesNotMatch(html,/<script>|<img>|<x>/);assert.match(html,/&lt;script>/);
});
test('M6 stale case result cannot replace current case or bind mutation handlers',async()=>{
 const h=harness(),p=h.ui.load(h.c,'CASE',1);h.c.currentCaseId='OTHER';h.reply();await p;assert.equal(h.nodes.size,0);
});
test('M6 permission/transport failure renders unverified and never demo or auto-write',async()=>{
 const h=harness(),p=h.ui.load(h.c,'CASE',1);h.calls.shift().error();h.calls.shift().callback({message:[]});await p;
 assert.match(h.nodes.get('#tc-exceptions-badge,#tc-open-exceptions-badge').textValue,/Chưa xác minh/);assert.equal(h.calls.length,0);
});
test('M6 create action posts selected User/Exception, then rereads, no actor or SLA default',async()=>{
 const h=harness(),p=h.ui.load(h.c,'CASE',1);h.reply();await p;
 h.nodes.get('#btn-add-action').event();const prompt=h.prompts[0];
 assert.equal(prompt.f.find(f=>f.fieldname==='owner_user').fieldtype,'Link');assert.equal(prompt.f.find(f=>f.fieldname==='due_date').default,undefined);
 prompt.cb({action_title:'Follow up',owner_user:'ops@test',shipment_exception:'EXC'});
 assert.equal(h.calls[0].type,'POST');assert.equal(h.calls[0].args.case_id,'CASE');assert.equal(h.calls[0].args.shipment_exception,'EXC');assert.equal(h.calls[0].args.user,undefined);
 h.calls.shift().callback({message:{success:true}});await new Promise(setImmediate);assert.equal(h.c.reloads,1);
});

async function loaded(){const h=harness(),p=h.ui.load(h.c,'CASE',1);h.reply();await p;return h;}
const click=(h,action)=>h.nodes.get('#tc-exceptions-body,#tc-actions-body').event.call({attr:key=>key==='data-id'?'DOC':action});
test('M6 Action reads permitted native document and prefills all current fields; unchanged values never post',async()=>{
 const h=await loaded(),pending=click(h,'update-action');
 assert.equal(h.calls[0].method,'frappe.client.get');assert.equal(h.calls[0].type,'GET');
 h.calls.shift().callback({message:{status:'In Progress',owner_user:'owner@test',due_date:'2026-12-15',notes:'Existing notes'}});await pending;
 const p=h.prompts[0],defaults=Object.fromEntries(p.f.map(f=>[f.fieldname,f.default]));
 assert.deepEqual(defaults,{status:'In Progress',owner_user:'owner@test',due_date:'2026-12-15',notes:'Existing notes'});
 p.cb({...defaults});assert.equal(h.calls.length,0);
 p.cb({...defaults,notes:'Updated notes'});assert.deepEqual(JSON.parse(JSON.stringify(h.calls[0].args)),{action_name:'DOC',notes:'Updated notes'});
 h.calls.shift().callback({message:{success:true}});await new Promise(setImmediate);
});
test('M6 assignment prefills current owner/deadline, keeps escalation and unchanged values',async()=>{
 const h=await loaded(),pending=click(h,'assign');h.calls.shift().callback({message:{assigned_to:'Administrator',due_date:'2026-12-02',status:'Escalated'}});await pending;
 const p=h.prompts[0],defaults=Object.fromEntries(p.f.map(f=>[f.fieldname,f.default||'']));
 assert.equal(defaults.assigned_to,'Administrator');assert.equal(defaults.due_date,'2026-12-02');assert.equal(defaults.status,'');
 p.cb({...defaults});assert.equal(h.calls.length,0);
 p.cb({...defaults,notes:'Follow up'});assert.equal(h.calls[0].args.due_date,undefined);assert.equal(h.calls[0].args.status,'');assert.equal(h.calls[0].args.assigned_to,'Administrator');
 h.calls.shift().callback({message:{success:true}});await new Promise(setImmediate);
});
test('M6 denied or stale native read never opens blank edit dialog or writes',async()=>{
 const h=await loaded();let pending=click(h,'update-action');h.calls.shift().error();await pending;assert.equal(h.prompts.length,0);assert.equal(h.calls.length,0);assert.equal(h.messages.length,1);
 pending=click(h,'assign');h.c.currentCaseId='OTHER';h.calls.shift().callback({message:{assigned_to:'Administrator'}});await pending;assert.equal(h.prompts.length,0);
});
