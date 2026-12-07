const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
for(const name of ['unified_logistics_hub.js','unified_logistics_hub.bundle.js']){
 const source=fs.readFileSync('apps/logistics_wizard/logistics_wizard/public/js/'+name,'utf8').replace(/\r\n/g,'\n');
 const method=source.slice(source.indexOf('    attempt_close_case()'),source.indexOf('    load_case(caseId)',source.indexOf('    attempt_close_case()')));
 function harness(canClose){
  const calls=[],messages=[];let confirm;
  const frappe={utils:{escape_html:s=>String(s).replace(/</g,'&lt;').replace(/>/g,'&gt;')},msgprint:m=>messages.push(m),confirm:(m,cb)=>{confirm=cb;},call:o=>calls.push(o)};
  const sandbox={frappe,__:(s)=>s};vm.runInNewContext('this.Subject=class {'+method+'}',sandbox);
  const c=new sandbox.Subject();c.currentData={case_id:'QA',quick_actions:{can_close:canClose,close_reasons:['<script>unsafe</script>']}};
  return {c,calls,messages,confirm:()=>confirm()};
 }
 test(name+': blocked close escapes reasons and never posts',()=>{
  const h=harness(false);h.c.attempt_close_case();assert.equal(h.calls.length,0);assert.doesNotMatch(h.messages[0].message,/<script>/);assert.match(h.messages[0].message,/&lt;script&gt;/);
 });
 test(name+': close posts captured case ID and relies on backend recheck',()=>{
  const h=harness(true);h.c.attempt_close_case();h.c.currentData={case_id:'OTHER'};h.confirm();assert.equal(h.calls.length,1);assert.equal(h.calls[0].type,'POST');assert.equal(h.calls[0].args.case_id,'QA');
 });
 test(name+': server ValidationError displays every escaped reason and refreshes current Case',()=>{
  const h=harness(true);h.c.currentCaseId='QA';h.c.load_case=id=>{h.c.reloaded=id;};h.c.attempt_close_case();h.confirm();
  const messages=JSON.stringify([JSON.stringify({message:'GATE_LCV: <unsafe>'}),JSON.stringify({message:'GATE_CLEARING: balance is not zero'})]);
  h.calls[0].error({responseJSON:{exc_type:'ValidationError',_server_messages:messages}});
  assert.equal(h.messages.at(-1).indicator,'red');assert.match(h.messages.at(-1).message,/GATE_LCV: &lt;unsafe&gt;/);
  assert.match(h.messages.at(-1).message,/GATE_CLEARING/);assert.equal(h.c.reloaded,'QA');assert.equal(h.calls.length,1);
 });
 test(name+': malformed/transport close failure uses fallback and never reloads another Case',()=>{
  const h=harness(true);h.c.currentCaseId='OTHER';h.c.load_case=id=>{h.c.reloaded=id;};h.c.attempt_close_case();h.confirm();
  h.calls[0].error({responseJSON:{_server_messages:'not JSON'}});
  assert.match(h.messages.at(-1).message,/Stage Gate/);assert.equal(h.c.reloaded,undefined);
 });
 test(name+': four gate states and evidence are rendered without raw HTML',()=>{
  const gate=source.slice(source.indexOf('// 14. Quick Actions & Stage Gate'),source.indexOf('class ShipmentTrackingHub'));
  assert.match(gate,/NOT_APPLICABLE/);assert.match(gate,/UNVERIFIED/);assert.match(gate,/escape\(g.reason\)/);assert.match(gate,/evidenceHtml\(g.evidence\)/);assert.doesNotMatch(gate,/JSON.stringify\(g.evidence/);
 });
 test(name+': rendered status colors, invoice label and closed button reflect server evidence',()=>{
  const start=source.indexOf('        if (data.quick_actions)',source.indexOf('// 14. Quick Actions & Stage Gate'));
  const end=source.indexOf('\n    }\n}',start);
  let html='';
  const sandbox={data:{header:{status:'Closed'},quick_actions:{can_close:true,stage_gate_items:['PASS','FAIL','UNVERIFIED','NOT_APPLICABLE'].map(status=>({code:'GATE_'+status,status,label:'Hóa đơn & đối soát chi phí',reason:'<unsafe>',evidence:{'<key>':['<value>',{effective:true}]} }))}},
   frappe:{utils:{escape_html:s=>String(s).replace(/</g,'&lt;').replace(/>/g,'&gt;')}},$:(selector)=>({html:value=>{html=value;}}),$q:(selector)=>{const el={html:value=>{html=value;return el;},off:()=>el,on:()=>el};return el;}};
  vm.runInNewContext(source.slice(start,end),sandbox);
  for(const color of ['#166534','#991b1b','#854d0e','#4b5563'])assert.ok(html.includes('color:'+color));
  assert.ok(html.includes('Hóa đơn & đối soát chi phí'));assert.match(html,/<dt>&lt;key&gt;<\/dt>/);assert.match(html,/&lt;value&gt;/);assert.doesNotMatch(html,/<pre>/);assert.match(html,/Chi tiết kiểm tra/);assert.doesNotMatch(html,/<unsafe>/);
  assert.match(html,/id="tc-btn-close-case" disabled/);assert.match(html,/Case đã đóng/);
  sandbox.data.header.status='Active';sandbox.data.quick_actions.can_close=false;
  vm.runInNewContext(source.slice(start,end),sandbox);
  assert.match(html,/Chưa thể đóng — Xem lý do/);assert.doesNotMatch(html,/id="tc-btn-close-case" disabled/);
 });
}
