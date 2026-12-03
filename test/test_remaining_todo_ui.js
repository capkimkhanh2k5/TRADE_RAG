const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const source=fs.readFileSync(path.join(root,'apps/logistics_wizard/logistics_wizard/doctype/trade_case/trade_case.js'),'utf8');
function harness(){let events,resolve,reject;const changes=[],intros=[];
 const frappe={ui:{form:{on:(dt,e)=>{events=e;}}},utils:{escape_html:s=>String(s).replace(/</g,'&lt;')},xcall:()=>new Promise((a,b)=>{resolve=a;reject=b;})};
 vm.runInNewContext(source,{frappe});const frm={doc:{name:'QA'},is_new:()=>false,set_df_property:(...a)=>changes.push(a),set_intro:(...a)=>intros.push(a)};
 return {frm,events,changes,intros,reply:r=>resolve(r),deny:()=>reject(Error('denied'))};}
test('Critical form disables only stage; recovery controls remain untouched',async()=>{const h=harness(),p=h.events.refresh(h.frm);h.reply({blocked:true,reason:'<critical>'});await p;assert.deepEqual(h.changes,[['current_stage','read_only',true]]);assert.match(h.intros[0][0],/&lt;critical>/);});
test('Recovered Critical form permits stage; stale response cannot change another Case',async()=>{const h=harness(),p=h.events.refresh(h.frm);h.reply({blocked:false});await p;assert.deepEqual(h.changes,[['current_stage','read_only',false]]);const stale=h.events.refresh(h.frm);h.frm.doc.name='OTHER';h.reply({blocked:true});await stale;assert.equal(h.changes.length,1);});
test('Permission or transport failure does not claim transition is safe',async()=>{const h=harness(),p=h.events.refresh(h.frm);h.deny();await p;assert.deepEqual(h.changes,[['current_stage','read_only',1]]);});
test('Formal assignment UI requires explicit owner and due date without default SLA',()=>{const s=fs.readFileSync(path.join(root,'apps/logistics_wizard/logistics_wizard/public/js/exception_operations.js'),'utf8');assert.match(s,/label:'Người phụ trách \(User đang hoạt động\)',reqd:1/);assert.match(s,/fieldname:'due_date',fieldtype:'Date',label:'Hạn xử lý',reqd:1/);assert.doesNotMatch(s,/due_date[^\n]*default:[^\n]*(today|add_days)/);});
