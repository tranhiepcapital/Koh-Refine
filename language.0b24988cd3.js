// Koh Refine language manager — Vietnamese (vi) default, with English and Simplified Chinese options.
const key='kohrefine.language.v1'
function language(tag){
  const base=tag?.split(/[-_]/)[0]?.toLowerCase()
  return base==='vi'?'vi':base==='zh'?'zh-CN':base==='en'?'en':null
}
function preferred(){
  return 'vi'
}
const query=new URL(location.href).searchParams.get('lang')
let choice
try{choice=language(localStorage.getItem(key))}catch{}
choice=query==='auto'?'vi':language(query)||choice||'vi'

const picker=document.createElement('label')
picker.id='site-language'
picker.translate=false
picker.innerHTML=`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
  <circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4" ry="9.5"/><path d="M2.5 12h19"/>
</svg><span></span><select>
  <option value="vi" lang="vi">Tiếng Việt</option>
  <option value="en" lang="en">English</option>
  <option value="zh-CN" lang="zh-CN">简体中文</option>
</select>`
document.querySelector('#title .home-foot .made').before(picker)
const select=picker.querySelector('select')
const caption=picker.querySelector('span')
let active='zh-CN',modules={}
const selected=()=>choice==='auto'?preferred():choice
const labels={vi:'Tiếng Việt',en:'English','zh-CN':'简体中文'}
const titles={
  vi:'Koh Refine · Hệ sinh thái Koh',
  en:'Koh Refine · Gate of Mists | Koh Ecosystem',
  'zh-CN':'Koh Refine · 雾隐山门 | Koh Ecosystem'
}
async function loadMod(lang){
  if(lang==='vi')return modules.vi??=await import('./vi.js')
  if(lang==='en')return modules.en??=await import('./en.de17d19c6f.js')
  return null
}
async function sync(){
  const next=selected()
  select.value=next
  select.setAttribute('aria-label',next==='vi'?'Ngôn ngữ':next==='en'?'Language':'语言')
  caption.textContent=labels[next]||'Tiếng Việt'
  if(next===active)return
  if(active!=='zh-CN'&&modules[active]){
    modules[active].toggle(false)
  }
  let mod=null
  if(next!=='zh-CN'){
    try{mod=await loadMod(next)}
    catch{
      if(selected()===next){
        select.value=active
        caption.textContent=(labels[next]||next)+' · Thử lại'
      }
      return
    }
    if(selected()!==next)return
  }
  document.documentElement.lang=next
  document.documentElement.classList.toggle('overseas',next==='vi'||next==='en')
  document.title=titles[next]||titles.vi
  if(mod)mod.toggle(true)
  active=next
}
select.addEventListener('change',()=>{
  choice=select.value
  try{localStorage.setItem(key,choice)}catch{}
  const url=new URL(location.href)
  if(url.searchParams.has('lang')){
    url.searchParams.delete('lang')
    try{history.replaceState(history.state,'',url)}catch{}
  }
  sync()
  select.blur()
})
sync()
