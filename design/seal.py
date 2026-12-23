# KOHR seal: the double-line K monogram recast as a xianxia sigil.
#   blender -b --python design/seal.py -- out.png [size] [samples]
# The diagonal is a sword breaking the ring, the leg turns into drifting qi,
# the rim carries the eight trigrams, ruyi clouds replace the shell crests.
import bpy,math,sys
from math import sin,cos,pi,tau,hypot
a=sys.argv[sys.argv.index('--')+1:];OUT=a[0];SIZE=int(a[1]) if len(a)>1 else 1024;SAMPLES=int(a[2]) if len(a)>2 else 96
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene

def node_mat(name,color,rough,metal=1,emit=None,bump=.0,low=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if emit:b.inputs['Emission Color'].default_value=(*emit[0],1);b.inputs['Emission Strength'].default_value=emit[1]
    if low:                                            # light at the crown, deep at the foot, like a cast token
        g=nt.nodes.new('ShaderNodeNewGeometry');x=nt.nodes.new('ShaderNodeSeparateXYZ');k=nt.nodes.new('ShaderNodeMapRange');q=nt.nodes.new('ShaderNodeMix');q.data_type='RGBA'
        k.inputs[1].default_value=-1.9;k.inputs[2].default_value=1.7
        nt.links.new(g.outputs['Position'],x.inputs[0]);nt.links.new(x.outputs['Y'],k.inputs[0]);nt.links.new(k.outputs[0],q.inputs[0])
        q.inputs[6].default_value=(*low,1);q.inputs[7].default_value=(*color,1);nt.links.new(q.outputs[2],b.inputs['Base Color'])
    if bump:
        n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;n.inputs['Detail'].default_value=7
        u=nt.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.02
        nt.links.new(n.outputs[0],u.inputs['Height']);nt.links.new(u.outputs[0],b.inputs['Normal'])
    return m
GOLD=node_mat('gold',(1,.60,.19),.27,bump=.45,low=(.40,.135,.025));PALE=node_mat('pale',(.93,.95,.9),.2,bump=.25,low=(.33,.46,.47));BRONZE=node_mat('bronze',(.34,.2,.085),.36,bump=.3)
INK=node_mat('ink',(.007,.016,.022),.42,.35,bump=.3);JADE=node_mat('jade',(.01,.24,.16),.1,0,((.02,.5,.34),.12));RED=node_mat('cinnabar',(.42,.028,.014),.4,.1,bump=.2)

U=lambda p:((p[0]-500)/250,(500-p[1])/250)          # 1000-unit artboard, y down
def shape(loops,mat,z,h,bev=.012):
    c=bpy.data.curves.new('s','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=h/2;c.bevel_depth=bev;c.bevel_resolution=3
    for L in loops:
        s=c.splines.new('POLY');s.points.add(len(L)-1);s.use_cyclic_u=True
        for i,p in enumerate(L):s.points[i].co=(*U(p),0,1)
    c.materials.append(mat);o=bpy.data.objects.new('s',c);o.location.z=z+h/2;S.collection.objects.link(o);return o
def circle(r,x=500,y=500,n=160):return[(x+r*cos(i*tau/n),y+r*sin(i*tau/n))for i in range(n)]
def ring(r0,r1,*k,**q):return shape([circle(r1),circle(r0)[::-1]],*k,**q)
def stroke(P,W):
    L,R=[],[]
    for i,(x,y) in enumerate(P):
        a=P[max(0,i-1)];b=P[min(len(P)-1,i+1)];d=hypot(b[0]-a[0],b[1]-a[1]) or 1;nx,ny=-(b[1]-a[1])/d,(b[0]-a[0])/d
        w=max(W(i/(len(P)-1)),.4)/2;L.append((x+nx*w,y+ny*w));R.append((x-nx*w,y-ny*w))
    return L+R[::-1]
def bez(p0,p1,p2,p3,n=48):return[tuple((1-t)**3*A+3*(1-t)**2*t*B+3*(1-t)*t*t*C+t**3*D for A,B,C,D in zip(p0,p1,p2,p3))for t in(i/n for i in range(n+1))]
def arc(r,a0,a1,n=80,x=500,y=500):return[(x+r*cos(a0+(a1-a0)*i/n),y+r*sin(a0+(a1-a0)*i/n))for i in range(n+1)]
def arcband(r0,r1,a0,a1,*k,**q):return shape([arc(r0,a0,a1)+arc(r1,a1,a0)],*k,**q)

# --- body ---
shape([circle(478)],BRONZE,0,.05);shape([circle(462)],INK,.05,.02);ring(456,480,GOLD,.05,.12,bev=.03);ring(372,384,GOLD,.05,.1,bev=.012)
TRI=[(1,1,1),(0,1,1),(1,0,1),(0,0,1),(1,1,0),(0,1,0),(1,0,0),(0,0,0)]
for i in range(8):                                    # trigrams, clear of the crests
    m=-pi/2+tau*(i+.5)/8
    for j in range(3):
        r=396+j*18
        for lo,hi in([(-.135,.135)] if TRI[i][j] else [(-.135,-.022),(.022,.135)]):arcband(r,r+10.5,m+lo,m+hi,GOLD,.07,.045,bev=.006)
for i in range(180):                                  # engraved rays kept from the original rim
    t=i*tau/180;d=(cos(t),sin(t));shape([stroke([(500+d[0]*r,500+d[1]*r)for r in(334,350,366)],lambda s:2.7)],BRONZE,.07,.02,bev=.003)
# inner ring, cut open where the sword passes (upper right)
gap=(-pi*.335,-pi*.175)
arcband(296,324,gap[1],gap[0]+tau,GOLD,.07,.15,bev=.02)

# --- K ---
def taper(w,a=.07,b=.07):return lambda t:w*min(1,(t/a if a and t<a else 1),((1-t)/b if b and t>1-b else 1))**.7
def lines(P,off,w,mat,z,h,**k):                       # the paired bars of the monogram
    for s in(-1,1):
        Q=[]
        for i,(x,y) in enumerate(P):
            a=P[max(0,i-1)];b=P[min(len(P)-1,i+1)];d=hypot(b[0]-a[0],b[1]-a[1]);Q.append((x-(b[1]-a[1])/d*off*s,y+(b[0]-a[0])/d*off*s))
        shape([stroke(Q,taper(w,**k))],mat,z,h,bev=.016)
seg=lambda p,q,n=40:[(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n)for i in range(n+1)]
# leg: double band that lets go into a cloud curl
leg=bez((478,520),(590,525),(648,610),(640,742));lines(leg,29,31,GOLD,.1,.17,a=.02,b=.16)
# crossbar of the hidden H, blown into two wisps of qi
for y,l,w in((452,726,30),(515,716,25)):
    shape([stroke(bez((560 if y<500 else 612,y+(10 if y<500 else 2)),(620,y-26),(668,y-2),(l+20,y-24)),lambda t,w=w:w*sin(pi*min(1,.1+t*.9))**.6)],GOLD,.1,.15,bev=.016)
# sword: pommel low left, point through the ring
A,B=(268,668),(812,146);d=hypot(B[0]-A[0],B[1]-A[1]);ux,uy=(B[0]-A[0])/d,(B[1]-A[1])/d;at=lambda s,o=0:(A[0]+ux*s-uy*o,A[1]+uy*s+ux*o)
for o in(-1,1):shape([[at(96,o*5),at(96,o*31),at(d-92,o*29),at(d-92,o*4)][::o]],PALE,.16,.2,bev=.018)
shape([[at(96,-5),at(96,5),at(d-90,3),at(d-90,-3)]],JADE,.16,.1,bev=.004)
shape([[at(d-93,-29),at(d-93,29),at(d-14,1.5),at(d-14,-1.5)]],PALE,.16,.2,bev=.018)
shape([stroke([at(0),at(48),at(96)],lambda t:22)],BRONZE,.16,.2,bev=.014)
for s in(22,46,70):shape([stroke([at(s-3),at(s),at(s+3)],lambda t:30)],GOLD,.17,.23,bev=.008)
shape([circle(19,*at(-10),n=60)],JADE,.18,.2,bev=.03)
g=[at(92+14*abs(o)**2.2*1.0,o*62)for o in[i/20 for i in range(-20,21)]];shape([stroke(g,lambda t:20*(.45+.55*sin(pi*t)))],GOLD,.16,.13,bev=.014)
# stem in front, as in the original
lines(seg((392,232),(392,764)),30,33,GOLD,.24,.2,a=.06,b=.06)

# --- studs, crests ---
for x in(190,810):
    shape([circle(24,x,500,60)],BRONZE,.1,.18,bev=.02)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.066,location=(*U((x,500)),.32),segments=48,ring_count=24);o=bpy.context.object;o.data.materials.append(JADE);bpy.ops.object.shade_smooth()
def curl(cx,cy,r,turn,a0,sg,w,z=.2):
    P=[(cx+sg*r*(1-.80*t)*cos(a0+turn*t),cy+r*(1-.80*t)*sin(a0+turn*t))for t in(i/70 for i in range(71))]
    return shape([stroke(P,lambda t:w*(1-.55*t)*min(1,.35+t*6))],GOLD,z,.14,bev=.014)
for flip in(1,-1):
    Y=lambda y:500+(y-500)*flip
    n0=len(S.collection.objects)
    shape([circle(62,500,58,90)],INK,.1,.05)
    for sg in(-1,1):
        curl(500+sg*82,72,41,4.6*1.0,pi*1.08,sg,19);curl(500+sg*36,58,31,4.4,pi*1.15,sg,16,z=.24)
    shape([stroke([(500,112),(500,80),(500,48),(500,2)],lambda t:46*sin(pi*(.12+.88*t))**1.1)],RED,.26,.14,bev=.02)
    shape([stroke([(500,98),(500,76),(500,52),(500,26)],lambda t:17*sin(pi*t)**.9)],PALE,.38,.06,bev=.012)
    if flip<0:
        for o in list(S.collection.objects)[n0:]:o.scale.y=-1

# --- light, camera ---
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');rp=nt.nodes.new('ShaderNodeValToRGB');mp=nt.nodes.new('ShaderNodeMath');mp.operation='MULTIPLY_ADD';mp.inputs[1].default_value=.5;mp.inputs[2].default_value=.5
nt.links.new(tc.outputs['Generated'],sep.inputs[0]);nt.links.new(sep.outputs['Y'],mp.inputs[0]);nt.links.new(mp.outputs[0],rp.inputs[0]);nt.links.new(rp.outputs[0],bg.inputs[0])
e=rp.color_ramp.elements;e[0].color=(.012,.03,.045,1);e[1].color=(.95,.86,.7,1);x=e.new(.5);x.color=(.16,.17,.17,1);x=e.new(.62);x.color=(.6,.5,.36,1);bg.inputs[1].default_value=.55
def area(loc,power,size,col):
    l=bpy.data.lights.new('a','AREA');l.energy=power;l.size=size;l.color=col;o=bpy.data.objects.new('a',l);o.location=loc;S.collection.objects.link(o)
    from mathutils import Vector;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-2.6,3.2,2.5),300,1.0,(1,.86,.62));area((3.6,-2.6,2.6),70,2,(.35,.85,1));area((-1.2,1.9,6.2),85,1.1,(1,.93,.82))
c=bpy.data.cameras.new('c');c.lens=60;c.sensor_width=36;o=bpy.data.objects.new('c',c);o.location=(0,0,7.3);S.collection.objects.link(o);S.camera=o
S.render.engine='CYCLES';S.cycles.samples=SAMPLES;S.cycles.use_denoising=True
S.render.film_transparent=True;S.render.resolution_x=S.render.resolution_y=SIZE;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - High Contrast' if 'AgX - High Contrast' in [i.identifier for i in S.view_settings.bl_rna.properties['look'].enum_items] else 'None'
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath=OUT;bpy.ops.render.render(write_still=True)
