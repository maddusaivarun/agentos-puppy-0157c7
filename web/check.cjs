const assert=require('node:assert/strict'),vm=require('node:vm');
const src=require('fs').readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0];
new vm.Script(src);
const el={},checks=[{value:'Consent',checked:false}];
const document={querySelectorAll:s=>s==='.controlCheck'?checks:[],getElementById:id=>el[id]??={style:{},classList:{toggle(){},add(){},remove(){}},options:[]},querySelector:()=>({click(){}})};
const ctx={document,AbortSignal,URLSearchParams,location:{hash:"",origin:"https://example.org"},sessionStorage:{setItem(k,v){this[k]=v},getItem(k){return this[k]},removeItem(k){delete this[k]}},localStorage:{getItem:()=>null},AbortController,setTimeout,clearTimeout,console,assert};
vm.runInNewContext(src.split('(function init()')[0]+`
drawWorkflowGraph=()=>{};toggleReport=()=>{};setStatus=m=>globalThis.message=m;
(async()=>{
let refreshed=0;
const user={id:'sample-id',email:'test@example.org'};
globalThis.fetch=async path=>({ok:true,json:async()=>{
 if(path.includes('grant_type=refresh_token')){refreshed++;return {user,access_token:'new',refresh_token:'renewed',expires_at:4000000000}}
 if(path.includes('grant_type=password'))return {user,access_token:'old',refresh_token:'initial',expires_at:1};
 if(path.includes('/auth/v1/user'))return user;
 return []
}});
byId('signin-email').value=user.email;byId('signin-password').value='fixture';
await signIn();assert.equal(refreshed,1);assert.equal(session.access_token,'new');
session=null;await resumeSession();assert.equal(session.user.email,user.email);
cacheSession(null);
globalThis.fetch=async()=>({ok:false,status:400,json:async()=>({msg:'Email not confirmed'})});
byId('signin-password').value='fixture';await signIn();assert.match(byId('auth-error').textContent,/Verify/);
assert.match(await chatAnswer("revenue 80000 costs 62000"),/18,000/);assert.match(await chatAnswer("leads 200 customers 24"),/12.00%/);assert.match(await chatAnswer("hello"),/Hi!/);
loadExample();byId('startDate').value='2026-12-30';await startWorkflow();
assert.match(await chatAnswer("run example"),/Seven reports/);assert.equal(state.reports.length,7);
assert.match(await chatAnswer("total revenue"),/2,80,000/);assert.match(await chatAnswer("profit 2026-02"),/16,000/);byId("notes").value="Users can unsubscribe. Retention is 30 days.";assert.match(await chatAnswer("document retention"),/30 days/);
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
byId('useChatAI').checked=true;
globalThis.File=class {};
globalThis.fetch=async (path,opts)=>{assert.equal(opts.headers.Authorization,undefined);assert.equal(JSON.parse(opts.body).question,'What is AI?');return {ok:true,json:async()=>({text:'fixture reply'})}};
assert.match(await chatAnswer('What is AI?'),/fixture reply/);
globalThis.fetch=async()=>({ok:false,json:async()=>({detail:'API quota exhausted.'})});
assert.match(await chatAnswer('Explain recursion'),/On-device AI/);
globalThis.LanguageModel=undefined;
assert.match(await chatAnswer('Explain recursion'),/Enable local AI/);
assert.match(byId('chatConnection').textContent,/quota exhausted/);
assert.match(await chatAnswer('revenue 80000 costs 62000'),/18,000/);
disconnectAI();assert.equal(byId('access').value,'');
const verified=['Consent','Unsubscribe','Access review','Retention'].map(value=>({value,checked:true}));
const conflict=analyze(parseRows(sample),'Review',verified,'2026-01-01','Consent verified. Consent later revoked. Unsubscribe tested. Access review completed. Retention 30 days.');
assert.equal(conflict.score,75);
assert.match(conflict.reports.CEO[1],/Hold outreach/);
assert.match(conflict.reports.COMPLIANCE[1],/Conflict/);
assert.match(conflict.reports.MARKETING[1],/Wilson/);
assert.equal(analyze(parseRows(sample),'Review',verified,'2026-01-01','').score,0);
assert.equal(hasPermission('CLOUD_JOBS'),false);
assert.equal(hasPermission('RECONFIGURE_AGENTS'),false);
console.log('Passed');
})()`,ctx)
