const assert=require('node:assert/strict'),vm=require('node:vm');
const src=require('fs').readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0];
new vm.Script(src);
const el={},checks=[{value:'Consent',checked:false}];
const document={querySelectorAll:s=>s==='.controlCheck'?checks:[],getElementById:id=>el[id]??={style:{},classList:{toggle(){}}},querySelector:()=>({click(){}})};
const ctx={document,localStorage:{getItem:()=>null},AbortController,setTimeout,clearTimeout,console,assert};
vm.runInNewContext(src.split('(function init()')[0]+`
drawWorkflowGraph=()=>{};toggleReport=()=>{};setStatus=m=>globalThis.message=m;
(async()=>{
assert.match(await chatAnswer("revenue 80000 costs 62000"),/18,000/);assert.match(await chatAnswer("leads 200 customers 24"),/12.00%/);assert.match(await chatAnswer("hello"),/Hi!/);
loadExample();byId('startDate').value='2026-12-30';await startWorkflow();
assert.match(await chatAnswer("run example"),/Seven reports/);assert.equal(state.reports.length,7);
assert.equal(state.reports.length,7,message);
assert.match(getChatReply('finance'),/52,000/);
assert.match(getChatReply('marketing'),/9.81%/);
assert.match(getChatReply('plan'),/2027-01-02/);
assert.match(getChatReply('summary'),/Hold outreach/);
assert.throws(()=>parseRows(sample.replace('02,','04,')));
assert.throws(()=>parseRows(sample.replace('150,12','150,151')));
const z=parseRows(sample.split('80000')[0]+'0,0,0,0,0\\n2026-02,0,0,0,0,0');
assert.match(skills(z,'test',document.querySelectorAll('.controlCheck'),'2026-01-01').reports.FINANCE[1],/unavailable/);
let calls=0;globalThis.LanguageModel={availability:async()=>'available',create:async()=>({prompt:async()=>String(++calls),destroy(){}})};
byId('localAI').checked=true;await startWorkflow();assert.equal(calls,7,message);
const old=state.reports;const run=startWorkflow();controller.abort();await run;assert.equal(state.reports,old);
console.log('Passed');
})()`,ctx)
