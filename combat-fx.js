// Koh Refine — chiến đấu hiệu ứng (combat presentation layer).
// The game bundle calls window.KohFX at a handful of points (hit, perfect, kill, hurt,
// ultimate, broken, reset). Nothing here changes damage, timing windows or seeded rolls.
const GOLD=[2.8,2,.75],EMBER=[3,.95,.22],BOLT=[.8,1.35,3],ICE=[.6,1.7,2.6],JADE=[.55,2.1,1.5],SOUL=[.85,.8,1.9]
const COMBO_WINDOW=2.6

const WORDS={
  vi:{unit:'Liên Trảm',ranks:['Sơ Phong','Phá Phong','Liên Hoàn','Kiếm Vũ','Vô Song','Thông Huyền'],broken:'Phá Thế'},
  en:{unit:'Combo',ranks:['Edge','Windbreak','Flow','Blade Dance','Peerless','Transcendent'],broken:'Broken'},
  'zh-CN':{unit:'连斩',ranks:['初锋','破风','连环','剑舞','无双','通玄'],broken:'破势'}
}
const RANK_AT=[3,8,16,30,50,80]
const words=()=>WORDS[document.documentElement.lang]||WORDS.vi

let root,combo,caption,edge
let count=0,lastHit=-9,rank=-1,lastBurst=-9,lastStop=-9,budget=0,budgetAt=-9,hideTimer=0

const systemCalm=matchMedia('(prefers-reduced-motion: reduce)')
const calm=opt=>opt?.motion==='off'||systemCalm.matches
const soft=opt=>calm(opt)||opt?.motion==='less'||opt?.p==='less'

function mount(){
  if(root?.isConnected)return true
  const hud=document.getElementById('hud')
  if(!hud)return false
  root=document.createElement('div')
  root.id='kfx'
  root.translate=false
  root.setAttribute('aria-hidden','true')
  root.innerHTML='<div class="kfx-edge"></div><div class="kfx-combo"><b></b><span></span><i></i></div><div class="kfx-caption"></div>'
  hud.append(root)
  ;[edge,combo,caption]=root.children
  return true
}

// Restart a one-shot CSS animation by toggling its class.
function replay(el,name){
  el.classList.remove(name)
  void el.offsetWidth
  el.classList.add(name)
}

function pulse(kind,opt){
  if(calm(opt)||!mount())return
  edge.dataset.kind=kind
  replay(edge,'on')
}

function title(text,kind,opt){
  if(!mount())return
  caption.dataset.kind=kind
  // Untranslated names come from the bundle in Chinese; #hud's translator handles them.
  caption.translate=kind!=='ult'?false:true
  caption.textContent=text
  caption.classList.toggle('calm',calm(opt))
  replay(caption,'on')
}

function endCombo(){
  count=0;rank=-1
  combo?.classList.remove('on')
}

function addCombo(t,fx,hero,opt){
  if(t-lastHit>COMBO_WINDOW)count=0,rank=-1
  lastHit=t;count++
  if(!mount()||count<3)return
  const w=words(),[num,name,bar]=combo.children
  let next=-1
  while(next+1<RANK_AT.length&&count>=RANK_AT[next+1])next++
  num.textContent=count
  name.textContent=w.unit+' · '+w.ranks[next]
  combo.dataset.rank=next
  combo.classList.add('on')
  if(!calm(opt)){replay(num,'bump');replay(bar,'drain')}
  if(next>rank&&next>0){
    // Each new rank releases a ring of sword intent around the hero.
    const c=next>=4?GOLD:next>=2?BOLT:JADE
    fx.shock(hero.pos,2.4+next*.5,c,.5,.4)
    if(!soft(opt))fx.emit({x:hero.pos.x,y:.3,z:hero.pos.z},14+next*6,{color:c,speed:2.6,up:3,life:.8,grav:-3,size:.085})
  }
  rank=next
  clearTimeout(hideTimer)
  hideTimer=setTimeout(endCombo,COMBO_WINDOW*1000)
}

const shake=(G,v,opt)=>{if(!calm(opt))G.shake=Math.max(G.shake,opt?.motion==='less'?v*.5:v)}
const stop=(G,v,opt)=>{
  if(calm(opt)||G.t-lastStop<.22)return
  lastStop=G.t;G.stop=Math.max(G.stop,v)
}
// Area skills can strike a whole wave in one frame: allow a few rich bursts per tenth of a second.
function rich(t){
  if(Math.abs(t-budgetAt)>.1)budgetAt=t,budget=0
  return ++budget<=4
}

// Vortex of sword-qi ribbons rendered in Blender (see README), tinted per technique.
let swirl
function vortex(fx,pos,size,color,dur,opt){
  if(!swirl){
    const Texture=fx.ink?.[0]?.constructor;if(!Texture)return
    const img=new Image();swirl=new Texture(img)
    img.onload=()=>{swirl.ready=true;swirl.needsUpdate=true};img.src='assets/fx/qi-swirl.webp'
  }
  if(!swirl.ready)return
  const still=calm(opt)
  color=color.map(c=>c*.2) // additive ribbons overlap; keep the hue instead of clipping to white
  fx.sprite(swirl,pos,Math.random()*6.283,size,size,{y:.1,dur,color,s0:still?1:.35,s1:1.1,spin:still?0:3.4,in:.06,order:5})
  if(!soft(opt))fx.sprite(swirl,pos,Math.random()*6.283,size*.62,size*.62,{y:.42,dur:dur*.8,color:color.map(c=>c*.55),s0:.5,s1:1.25,spin:-4.6,in:.06,order:5})
}
const HUE={rain:BOLT,thunder:[1.3,1.1,3],frost:ICE,dash:EMBER,stars:GOLD,sky:BOLT,well:JADE}

window.KohFX={
  swing({actor,atk,brush,opt}){
    // Finishing cuts that travel leave an ink afterimage so the reach of the swing can be read.
    if(!calm(opt)&&(actor.travel||0)>.7&&(atk.big||atk.spin||!atk.next))brush.echoes?.capture(actor)
  },
  cast({kind,fx,hero,opt}){
    const c=HUE[kind]||BOLT
    vortex(fx,hero.pos,5.2,c,.85,opt)
    fx.emit({x:hero.pos.x,y:.2,z:hero.pos.z},soft(opt)?8:22,{color:c,speed:1.8,up:3.4,life:.85,grav:-3.5,size:.08,spread:3})
  },
  hit({target,kind,crit,finisher,fx,G,hero,opt}){
    const t=G.t
    if(!swirl)vortex(fx,hero.pos,.01,GOLD,.01,opt)
    if(kind!=='fire')addCombo(t,fx,hero,opt)
    if(!rich(t))return
    const p=target.pos,big=target.T?.fixed?1:Math.max(1,target.r||1)
    const at={x:p.x,y:1.15*big,z:p.z},away=Math.atan2(p.x-hero.pos.x,p.z-hero.pos.z)
    const dir={x:Math.sin(away),y:.25,z:Math.cos(away)},lite=soft(opt)
    if(kind==='fire'){fx.emit(at,lite?3:7,{color:EMBER,speed:1.4,up:2.4,life:.6,grav:-4,size:.075});return}
    if(target.frost>0)fx.emit(at,lite?4:10,{color:ICE,speed:4.6,up:1.4,life:.42,grav:11,size:.07,dir})
    if(target.heat>0)fx.emit(at,lite?3:8,{color:EMBER,speed:3.2,up:2,life:.5,grav:-2,size:.075,dir})
    if(crit){
      // Hội Tâm: a crossed cut, a gold ground seal and a beat of hit-stop.
      if(!lite)for(const s of[-1,1])fx.crescent(at,away+s*.5,2.1*big,s,{color:GOLD,y:1.1*big,dur:.17,roll:.62})
      fx.impact(p,2.1*big,GOLD,.55)
      fx.emit(at,lite?10:26,{color:GOLD,speed:9.5,up:1.6,life:.42,grav:10,size:.085,dir})
      fx.flash(at,0xffd98a,70,.16)
      stop(G,.042,opt);shake(G,.34,opt)
    }else if(finisher){
      fx.shock(p,2.5*big,BOLT,.32,.45)
      fx.emit(at,lite?6:16,{color:BOLT,speed:8,up:1.2,life:.34,grav:9,size:.08,dir})
      stop(G,.026,opt);shake(G,.26,opt)
    }else if(kind==='ult')fx.emit(at,lite?5:14,{color:GOLD,speed:6,up:3,life:.6,grav:2,size:.09})
  },
  perfect({parry,fx,G,hero,opt}){
    pulse(parry?'gold':'jade',opt)
    if(!parry)return
    fx.circle(hero.pos,2.7,{gold:!0,dur:.7,draw:.14,pattern:2}).a=.5
    fx.emit({x:hero.pos.x,y:1.2,z:hero.pos.z},soft(opt)?12:34,{color:GOLD,speed:7.5,up:1.8,life:.55,grav:5,size:.08})
  },
  kill({target,fx,G,opt}){
    // The released soul drifts upward; elites leave a brief column of light.
    if(target.T?.fixed||!rich(G.t))return
    const p=target.pos,lite=soft(opt)
    fx.emit({x:p.x,y:.6,z:p.z},lite?8:24,{color:SOUL,speed:1.3,up:3.6,life:1.35,grav:-4.5,size:.1,drag:1.3})
    fx.shock(p,2.6,SOUL,.5,.35)
    if(!target.elite)return
    if(!lite&&G.t-lastBurst>.5)lastBurst=G.t,fx.pillar(p,1.3,6,GOLD,.6)
    stop(G,.06,opt);shake(G,.5,opt)
  },
  hurt({opt}){pulse('blood',opt);endCombo()},
  ultimate({name,kind,fx,hero,opt}){
    title(name,'ult',opt);pulse(kind==='well'?'jade':kind==='sky'?'bolt':'gold',opt)
    vortex(fx,hero.pos,9.5,HUE[kind]||GOLD,1.5,opt)
    fx.shock(hero.pos,7,kind==='well'?JADE:kind==='sky'?BOLT:GOLD,.7,.5)
  },
  broken({boss,fx,opt}){
    title(words().broken,'broken',opt);pulse('gold',opt)
    fx.shock(boss.pos,8,GOLD,.75,.6);fx.impact(boss.pos,5,GOLD,1.1)
  },
  reset(){
    endCombo();clearTimeout(hideTimer);lastHit=lastStop=lastBurst=budgetAt=-9
    if(root)for(const el of[edge,caption])el.classList.remove('on')
  }
}
