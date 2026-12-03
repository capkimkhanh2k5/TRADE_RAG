const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
function harness(){
 const calls=[],nodes=new Map(),prompts=[],messages=[],routes=[];
 const jq=s=>{if(typeof s==='object')return s;if(!nodes.has(s))nodes.set(s,{html(v){this.htmlValue=v;return this;},text(v){this.textValue=v;return this;},off(){this.event=null;return this;},on(...a){this.event=a.at(-1);return this;}});return nodes.get(s);};
 const frappe={utils:{escape_html:s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;')},call:o=>calls.push(o),prompt:(f,cb,title)=>prompts.push({f,cb,title}),msgprint:m=>messages.push(m),set_route:(...args)=>routes.push(args)};
 const window={jQuery:jq};vm.runInNewContext(fs.readFileSync('apps/logistics_wizard/logistics_wizard/public/js/exception_operations.js','utf8'),{window,frappe});
 const c={currentCaseId:'CASE',_m6Ticket:1,$el:jq,load_case(){this.reloads=(this.reloads||0)+1;}};
 return {ui:window.LogisticsExceptionUI,c,calls,nodes,prompts,messages,routes,reply(items=[],actions=[]){calls.shift().callback({message:{total_open:items.length,overdue:0,items}});calls.shift().callback({message:actions});}};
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

const responsibilities=[{label:'Trưởng kho',action_title:'Trưởng kho: Xử lý chênh lệch nhập kho'},
 {label:'Phụ trách bảo hiểm',action_title:'Phụ trách bảo hiểm: Xử lý chênh lệch nhập kho'}];
const incident={id:'EXC-WH',severity:'CRITICAL',can_write:true,responsibilities};
async function withIncidents(items,actions=[]){const h=harness(),p=h.ui.load(h.c,'CASE',1);h.reply(items,actions);await p;return h;}
const incidentClick=(h,id,action)=>h.nodes.get('#tc-exceptions-body,#tc-actions-body').event.call({attr:key=>key==='data-id'?id:action});

test('Port Lead uses existing assignment dialog only for server-approved writable context',async()=>{
 const h=await withIncidents([{id:'RED',can_write:true,port_lead_assignment:true}]);
 assert.match(h.nodes.get('#tc-exceptions-body').htmlValue,/Phân công khẩn cấp: Port Lead/);
 const pending=incidentClick(h,'RED','port-lead');assert.equal(h.calls[0].args.doctype,'Shipment Exception');
 h.calls.shift().callback({message:{assigned_to:'port@test',due_date:'2026-12-15',status:'Open'}});await pending;
 const p=h.prompts[0];assert.equal(p.title,'Phân công khẩn cấp: Port Lead');
 assert.equal(p.f.find(f=>f.fieldname==='assigned_to').options,'User');
 assert.equal(p.f.find(f=>f.fieldname==='assigned_to').default,'port@test');
 assert.equal(p.f.find(f=>f.fieldname==='due_date').default,'2026-12-15');assert.equal(h.calls.length,0);
 p.cb({assigned_to:'port@test',due_date:'2026-12-16',status:'Open'});
 assert.match(h.calls[0].method,/assign_exception$/);assert.equal(h.calls[0].args.exception_name,'RED');
 for(const item of [{id:'OTHER',can_write:true},{id:'DENIED',can_write:false,port_lead_assignment:true}]){
  const other=await withIncidents([item]);assert.doesNotMatch(other.nodes.get('#tc-exceptions-body').htmlValue,/Phân công khẩn cấp: Port Lead/);
  await incidentClick(other,item.id,'port-lead');assert.equal(other.prompts.length,0);assert.equal(other.calls.length,0);
 }
});

test('Warehouse responsibility labels stay visible; two independent dialogs require User and due date without defaults',async()=>{
 const h=await withIncidents([incident]);const html=h.nodes.get('#tc-exceptions-body').htmlValue;
 assert.match(html,/Trách nhiệm: Trưởng kho · Phụ trách bảo hiểm/);
 for(let i=0;i<2;i++){
  await incidentClick(h,incident.id,'warehouse-'+i);const p=h.prompts[i];
  assert.equal(p.f.find(f=>f.fieldname==='action_title').default,responsibilities[i].action_title);
  assert.equal(p.f.find(f=>f.fieldname==='action_title').read_only,1);
  for(const name of ['owner_user','due_date']){const f=p.f.find(f=>f.fieldname===name);assert.equal(f.reqd,1);assert.equal(f.default,undefined);}
  p.cb({owner_user:['warehouse@test','insurance@test'][i],due_date:['2026-12-15','2026-12-16'][i]});
  const call=h.calls.shift();assert.equal(call.args.department,'Warehouse');assert.equal(call.args.shipment_exception,incident.id);assert.equal(call.args.action_title,responsibilities[i].action_title);
  assert.equal(call.args.owner_user,['warehouse@test','insurance@test'][i]);assert.equal(call.type,'POST');
  call.callback({message:{success:true,name:'ACTION-'+i}});await new Promise(setImmediate);
 }
 assert.equal(h.c.reloads,2);
});

test('Warehouse existing assignment opens its native form without creating or overwriting',async()=>{
 const h=await withIncidents([incident],[{id:'EXISTING',shipment_exception:incident.id,action:responsibilities[0].action_title,owner:'old@test',date:'2026-12-10'}]);
 assert.match(h.nodes.get('#tc-exceptions-body').htmlValue,/Xem việc: Trưởng kho/);
 await incidentClick(h,incident.id,'warehouse-0');assert.deepEqual(h.routes,[['Form','Trade Action Item','EXISTING']]);
 assert.equal(h.prompts.length,0);assert.equal(h.calls.length,0);
 const denied=await withIncidents([{...incident,can_write:false}]);
 assert.match(denied.nodes.get('#tc-exceptions-body').htmlValue,/Trách nhiệm:/);
 assert.doesNotMatch(denied.nodes.get('#tc-exceptions-body').htmlValue,/data-m6="warehouse-/);
 await incidentClick(denied,incident.id,'warehouse-0');assert.equal(denied.prompts.length,0);
});

test('Warehouse stale/repeated submissions do not write twice; backend reuse opens the existing action',async()=>{
 const h=await withIncidents([incident]);await incidentClick(h,incident.id,'warehouse-1');const p=h.prompts[0];
 const values={action_title:responsibilities[1].action_title,shipment_exception:incident.id,owner_user:'insurance@test',due_date:'2026-12-16'};
 p.cb(values);p.cb(values);assert.equal(h.calls.length,1);
 h.calls.shift().callback({message:{success:true,created:false,name:'EXISTING'}});await new Promise(setImmediate);
 assert.deepEqual(h.routes,[['Form','Trade Action Item','EXISTING']]);
 h.c.currentCaseId='OTHER';p.cb(values);assert.equal(h.calls.length,0);
 const stale=await withIncidents([incident]);await incidentClick(stale,incident.id,'warehouse-1');
 stale.prompts[0].cb(values);stale.c.currentCaseId='OTHER';
 stale.calls.shift().callback({message:{success:true,created:false,name:'OLD'}});await new Promise(setImmediate);
 assert.equal(stale.routes.length,0);assert.equal(stale.c.reloads,undefined);
});
