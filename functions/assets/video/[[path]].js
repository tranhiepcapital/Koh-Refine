// Safari only plays video from servers that answer byte ranges; Pages' static assets do not.
export async function onRequest({request,next}){
  const full=await next()
  if(full.status!==200||!/^video\//.test(full.headers.get('content-type')||''))return full
  const headers=new Headers(full.headers)
  headers.set('accept-ranges','bytes')
  const m=request.method==='GET'&&/^bytes=(\d*)-(\d*)$/.exec(request.headers.get('range')||'')
  if(!m||!m[1]&&!m[2])return new Response(full.body,{status:200,headers})
  const data=await full.arrayBuffer(),size=data.byteLength
  const start=m[1]?+m[1]:Math.max(0,size-+m[2])
  const end=m[1]&&m[2]?Math.min(+m[2],size-1):size-1
  if(start>=size||start>end)return new Response(null,{status:416,headers:{'content-range':`bytes */${size}`}})
  headers.set('content-range',`bytes ${start}-${end}/${size}`)
  headers.set('content-length',String(end-start+1))
  return new Response(data.slice(start,end+1),{status:206,headers})
}
