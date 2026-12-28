// Check model access only. Never log credentials, response bodies or account data.
async function verify(){
 const key=(process.env.OPENAI_API_KEY||process.env.sai||'').trim()
 if(!key||process.env.VERCEL_ENV!=='production')return
 const model=encodeURIComponent(process.env.OPENAI_MODEL||'gpt-4.1-mini')
 const r=await fetch('https://api.openai.com/v1/models/'+model,{headers:{Authorization:'Bearer '+key},signal:AbortSignal.timeout(12000),redirect:'error'})
 console.log('AgentOS model metadata HTTP '+r.status)
}
verify().catch(()=>console.log('AgentOS model metadata unavailable'))

// Package only the Python CPU runtime. The wheel also includes a duplicate
// standalone library tree which exceeds the serverless bundle size limit.
if(process.env.VERCEL){
 const {execFileSync}=require('node:child_process')
 execFileSync('python3',['-c',`
import urllib.request, hashlib, zipfile, io
url='https://github.com/abetlen/llama-cpp-python/releases/download/v0.3.38/llama_cpp_python-0.3.38-py3-none-manylinux2014_x86_64.manylinux_2_17_x86_64.whl'
blob=urllib.request.urlopen(url, timeout=60).read()
if hashlib.sha256(blob).hexdigest()!='9a27213ff2b65614f3a25d87cf1721829588ed475650e84ded16a8dedb033426':
    raise ValueError('Unexpected llama.cpp package')
with zipfile.ZipFile(io.BytesIO(blob)) as wheel:
    for name in wheel.namelist():
        if name.startswith(('llama_cpp/', 'llama_cpp_python.libs/','llama_cpp_python-0.3.38.dist-info/')) and not name.endswith('.so.1.0.0') or name.startswith('llama_cpp_python.libs/'):
            wheel.extract(name, 'inference')
`],{stdio:'inherit'})
}
