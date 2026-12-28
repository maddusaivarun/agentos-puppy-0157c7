// Check model access only. Never log credentials, response bodies or account data.
async function verify(){
 const key=(process.env.OPENAI_API_KEY||process.env.sai||'').trim()
 if(!key||process.env.VERCEL_ENV!=='production')return
 const model=encodeURIComponent(process.env.OPENAI_MODEL||'gpt-4.1-mini')
 const r=await fetch('https://api.openai.com/v1/models/'+model,{headers:{Authorization:'Bearer '+key},signal:AbortSignal.timeout(12000),redirect:'error'})
 console.log('AgentOS model metadata HTTP '+r.status)
}
verify().catch(()=>console.log('AgentOS model metadata unavailable'))
