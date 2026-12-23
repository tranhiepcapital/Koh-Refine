// Koh Refine — lớp thân pháp (secondary body motion for the hero).
// Runs inside the hero's pose layer: after the clip is sampled and before feet are planted,
// so the torso can carry weight while the soles stay where the game put them.
// Purely visual: hit windows, travel and speed are untouched.
const {sin,cos,exp,min,max,abs,PI}=Math
const clamp=(v,a,b)=>min(b,max(a,v))
const ATTACK=/^(atk\d|pike|great|rip|counter|falling|thrust)/
const CAST=/^(heavy|ult|cast)/

// Semi-implicit damped spring; sub-stepped so a slow frame cannot make it explode.
class Spring{
  constructor(k,c){this.k=k;this.c=c;this.x=this.v=0}
  step(target,dt){
    const n=Math.ceil(dt/.012),h=dt/n
    for(let i=0;i<n;i++){this.v+=(this.k*(target-this.x)-this.c*this.v)*h;this.x+=this.v*h}
    return this.x
  }
  kick(v){this.v+=v}
  clear(){this.x=this.v=0}
}

class HeroMotion{
  constructor(motion){
    this.m=motion
    const at=n=>motion.rig.model.getObjectByName(n)
    this.waist=at('Waist');this.chest=at('Spine01');this.upper=at('Spine02');this.head=at('Head')
    const info=motion.rig.d.info
    this.neutral=[this.waist,this.chest,this.upper].map(b=>b&&info.rest.get(info.bones[b.name]).q.clone())
    this.pitch=new Spring(120,13);this.roll=new Spring(105,12.5);this.yaw=new Spring(150,13)
    this.headYaw=new Spring(95,11);this.lift=new Spring(140,17)
    this.run=this.fly=this.swing=0;this.speed=this.side=0;this.time=0;this.last='';this.face=null;this.prevYaw=0
  }
  drive(actor,dt,cut){
    // Acceleration in the hero's own frame: the body answers changes of pace, not pace itself.
    if(cut||!(dt>0)){this.fwd=this.lat=this.turn=0;this.face=actor.face;this.speed=this.side=0;return}
    const s=sin(actor.face),c=cos(actor.face),vx=actor.vel.x,vz=actor.vel.z
    const f=vx*s+vz*c,l=vx*c-vz*s
    this.fwd=clamp((f-this.speed)/dt,-60,60);this.lat=clamp((l-this.side)/dt,-60,60)
    this.speed=f;this.side=l
    let t=this.face==null?0:actor.face-this.face
    t=Math.atan2(sin(t),cos(t));this.turn=clamp(t/dt,-9,9);this.face=actor.face
  }
  layer(anim,progress,dt,speed,strength){
    if(!(dt>0)||!this.waist||!strength)return
    dt=min(dt,.06);this.time+=dt
    const running=anim==='run',flying=anim==='fly',attack=ATTACK.test(anim),cast=CAST.test(anim)
    const ease=(v,to,r)=>v+(to-v)*(1-exp(-r*dt))
    this.run=ease(this.run,running?clamp(speed/4.6,0,1.15):0,11)
    this.fly=ease(this.fly,flying?1:0,9)
    if(anim!==this.last){
      if(attack)this.pitch.kick(-1.9)          // gather before the cut
      if(cast)this.pitch.kick(-2.6),this.lift.kick(.6)
      if(this.last==='run'&&/^idle/.test(anim))this.pitch.kick(-1.9)
      this.last=anim
    }
    // Widen the clip's own torso wind-up and follow-through instead of inventing new ones.
    const bell=attack||cast?sin(PI*clamp(progress,0,1)):0
    this.swing=ease(this.swing,bell,26)
    if(this.swing>.01)[this.waist,this.chest,this.upper].forEach((b,i)=>{
      const wide=b.quaternion.clone(),rest=this.neutral[i]
      const inv=rest.clone().invert().multiply(wide);if(inv.w<0)inv.set(-inv.x,-inv.y,-inv.z,-inv.w)
      const angle=2*Math.acos(clamp(inv.w,-1,1)),grow=min(.42,angle*.5)*this.swing*strength
      if(angle>.02){const n=sin((angle+grow)/2)/sin(angle/2);inv.set(inv.x*n,inv.y*n,inv.z*n,cos((angle+grow)/2));b.quaternion.copy(rest).multiply(inv)}
    })
    // Sampled torso yaw rate feeds a lagging head and shoulders (overlapping action).
    const q=this.waist.quaternion,yawNow=2*Math.atan2(q.y,q.w)
    let rate=(yawNow-this.prevYaw);rate=clamp(Math.atan2(sin(rate),cos(rate))/dt,-14,14);this.prevYaw=yawNow

    const pitch=this.pitch.step(clamp(this.fwd*.0072,-.3,.27)+.085*this.run+.16*this.fly+(attack?.12*bell:0),dt)
    const roll=this.roll.step(clamp(-this.lat*.0062,-.24,.24)+clamp(-this.turn*.05,-.26,.26)*max(this.run,this.fly),dt)
    const yaw=this.yaw.step(clamp(this.turn*.028,-.2,.2)+(attack?clamp(rate*.012,-.13,.13):0),dt)
    const look=this.headYaw.step(clamp(this.turn*.05,-.32,.32)-(attack?clamp(rate*.022,-.2,.2):0),dt)

    const phase=this.m.gait?.swing||0,r=this.run*strength,g=strength
    const breath=sin(this.time*1.75)*(1-this.run)*(1-this.fly),sway=sin(this.time*.83)*(1-this.run)
    // Phases match the run clip (measured against gait.swing) so the twist adds to the stride;
    // the head turns back against the shoulders and stays on the horizon.
    this.waist.rotateX(g*pitch*.5);this.waist.rotateY(-r*.05*sin(phase+2.95)+g*yaw*.55);this.waist.rotateZ(-r*.06*sin(phase-2.45)+g*(roll*.6+.012*sway))
    this.chest.rotateX(g*(pitch*.38+.011*breath));this.chest.rotateY(-r*.085*sin(phase+2.95)+g*yaw*.35)
    this.upper?.rotateX(g*(pitch*.12+.016*breath));this.upper?.rotateY(-r*.085*sin(phase+2.75));this.upper?.rotateZ(r*.03*sin(phase-2.45)+g*roll*.32)
    if(this.head){this.head.rotateX(-g*pitch*.72+r*.022*cos(2*phase));this.head.rotateY(g*look+r*.15*sin(phase+2.85));this.head.rotateZ(-g*roll*.62)}
    const lift=this.lift.step(0,dt)
    this.m.rig.holder.position.y+=g*(r*.017*(1+sin(2*phase-.97))+this.fly*.045*sin(this.time*3.1)+clamp(lift,0,.09))
  }
}

let level=1
const all=new WeakMap()
const of=m=>{let h=all.get(m);if(!h)all.set(m,h=new HeroMotion(m));return h}
window.KohMotion={
  // Cross-fades between actions: long enough to read as a movement, short enough to stay responsive.
  fade:(anim,base)=>base==null?base:anim==='roll'||anim==='guard'?base+.022:anim==='run'?.12:/^idle/.test(anim)?.16:ATTACK.test(anim)?.082:base+.04,
  drive(m,actor,dt,cut,opt){level=opt?.motion==='off'?0:opt?.motion==='less'?.6:1;of(m).drive(actor,dt,cut)},
  layer(m,anim,progress,dt,speed){of(m).layer(anim,progress,dt,speed,level)},
  debug:m=>all.get(m)
}
