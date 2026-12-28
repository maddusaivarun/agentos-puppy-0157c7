const sample='month,revenue,cost,ad_spend,leads,customers\n2026-01,80000,71000,6000,150,12\n2026-02,92000,76000,7000,180,16\n2026-03,108000,81000,8000,200,24';
function parseRows(raw){
 const [head,...lines]=raw.trim().split(/\r?\n/);
 if(head.trim()!==sample.split('\n')[0]||lines.length<2||lines.length>120)
 throw Error('Use the exact CSV header shown and 2–120 consecutive months. Cost includes ad spend.');
 let last;
 return lines.map((line,i)=>{
 const [label,...fields]=line.split(',').map(x=>x.trim());
 const month=Number(label.slice(0,4))*12+Number(label.slice(5));
 if(!/^\d{4}-(0[1-9]|1[012])$/.test(label)||i&&month!==last+1||fields.length!==5||
 fields.some((x,j)=>!(j<3?/^\d{1,12}(\.\d{1,2})?$/:/^\d{1,10}$/).test(x)))
 throw Error('Check row '+(i+2)+' for missing months or invalid numbers.');
 last=month;
 const [val,cost,ads,leads,wins]=fields.map(Number);
 if(ads>cost||wins>leads)throw Error('Row '+(i+2)+': spend exceeds cost or customers exceed leads.');
 return {label,val,cost,ads,leads,wins};
 });
}
function skills(rows,goal,checks,start){
 const n=rows.length,a=rows.at(-1),b=rows.at(-2);
 const sum=k=>rows.reduce((s,r)=>s+r[k],0);
 const money=v=>'₹'+v.toLocaleString('en-IN',{maximumFractionDigits:2});
 const pct=(x,y)=>y?(100*x/y).toFixed(2)+'%':'unavailable (zero baseline)';
 const rev=sum('val'),profit=rev-sum('cost'),wins=sum('wins'),leads=sum('leads');
 const mean=rev/n,mid=(n-1)/2;
 const slope=rows.reduce((s,r,i)=>s+(i-mid)*(r.val-mean),0)/(n*(n*n-1)/12);
 const forecast=[1,2,3].map(i=>money(Math.max(0,mean+(mid+i)*slope)));
 const peak=rows.reduce((p,r)=>p.val>=r.val?p:r);
 const gaps=checks.filter(c=>!c.checked).map(c=>c.value);
 const score=Math.round(100*(1-gaps.length/checks.length));
 const risk=gaps.length?'Hold outreach until verified: '+gaps.join(', '):'Request final human approval before outreach.';
 const action=!leads?'Set up lead tracking':!wins?'Review signup friction before spending more':profit<0?'Pause spend increases and review costs':a.val<b.val?'Investigate the revenue decline':'Test a new landing page against the current page';
 const date=d=>{let t=new Date(start+'T00:00:00Z');t.setUTCDate(t.getUTCDate()+d);return t.toISOString().slice(0,10)};
 const reports={
 DATA_ANALYST:['Revenue trends',n+' months from '+rows[0].label+' through '+a.label+'\nMonthly average '+money(mean)+' • Peak '+peak.label+' at '+money(peak.val)+'\nLatest change '+money(a.val-b.val)+' ('+pct(a.val-b.val,b.val)+')\nLinear trend '+money(slope)+' per month.'],
 FINANCE:['Profit and forecast','Revenue '+money(rev)+' • Costs '+money(sum('cost'))+'\nOperating result '+money(profit)+' • Margin '+pct(profit,rev)+'\nNext three monthly revenue estimates: '+forecast.join(' → ')+'\nLeast-squares trend, floored at zero. Assumes steady conditions.'+(n<6?' Short history. Treat as exploratory.':'')],
 MARKETING:['Acquisition experiment',wins+' customers from '+leads+' leads • Conversion '+pct(wins,leads)+'\nAd spend per acquired customer '+(wins?money(sum('ads')/wins):'unavailable')+'\n'+action+'. '+(leads?'At the same lead volume, a one percentage point lift (capped at 100%) means up to '+Math.min(leads-wins,Math.ceil(leads*.01))+' more customers.':'Record visits, leads and purchases first.')],
 COMPLIANCE:['Evidence checklist',score+'% of self-reported checks marked. No independent verification.\n'+checks.map(c=>(c.checked?'✓ ':'○ ')+c.value).join('\n')+'\n'+risk],
 PROJECT_MANAGER:['Delivery plan',date(0)+' • Analyst — validate '+n+' monthly records for “'+goal+'”.\n'+date(1)+' • Finance — review '+money(profit)+' operating result.\n'+date(2)+' • Marketing — '+action+'.\n'+date(3)+' • Compliance — '+risk+'\n'+date(10)+' • CEO — compare results against '+pct(wins,leads)+' baseline conversion.'],
 COMMUNICATION:['Internal draft • unsent','Subject: Decision needed by '+date(3)+' — '+goal+'\n\nHi team,\nOur latest monthly revenue is '+money(a.val)+', a change of '+pct(a.val-b.val,b.val)+'. I propose we take this step: '+action.toLowerCase()+'.\n'+risk+' Please reply with blockers before our review on '+date(3)+'.\n\nThanks,\nOperations'],
 CEO:['Executive decision',goal+'\n\n'+action+'.\nOperating result '+money(profit)+' • Latest revenue change '+pct(a.val-b.val,b.val)+' • Conversion '+pct(wins,leads)+'\n'+risk+'\nDecision review '+date(3)+'.']
 };
 return {reports,score};
}

if(typeof module!=="undefined")module.exports={sample,parseRows,skills};
