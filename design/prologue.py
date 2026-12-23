# Clean prologue for the in-game player (which draws its own captions and scene names).
#   python3 design/prologue.py source-with-audio.mp4 out.mp4 workdir
# Pictures come from the original plates; narration and music come from the source video.
import sys,subprocess as sp,math,os
from multiprocessing import Pool
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SRC,OUT,TMP=sys.argv[1:4];W,H,FPS=1600,900,30
SEC=[10.139+.44,11.875+.44,7.33+.44,7.758+.44]           # same clock as the player
ART=['assets/plates/opening1.webp','assets/plates/opening2.webp','assets/plates/opening3.webp','assets/ui/mountain-gate.webp']
EDGE=[round(sum(SEC[:i])*FPS) for i in range(5)]
#      zoom from→to, focus from→to
CAM=[(1.03,1.15,(.50,.52),(.47,.44)),(1.14,1.03,(.60,.62),(.50,.50)),(1.03,1.14,(.50,.50),(.55,.47)),(1.12,1.02,(.60,.46),(.52,.50))]
MOTE=[(190,(205,220,245),(-46,58),1.9),(46,(255,190,110),(7,-16),1.5),(60,(255,206,140),(9,-26),1.6),(120,(190,200,255),(-58,14),2.0)]
def pcm(f,sr=8000):
    return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
def starts():
    a=pcm(SRC);r=[]
    for i in range(4):
        v=pcm(f'assets/voice/v_p{i+1}.mp3');n=1<<(len(a)+len(v)).bit_length()
        c=np.fft.irfft(np.fft.rfft(a,n)*np.conj(np.fft.rfft(v,n)),n)[:len(a)];k=int(c.argmax());e=float(c[k]/(np.linalg.norm(v)*np.linalg.norm(a[k:k+len(v)])+1e-9));r.append((k/8000,round(e,2)))
    return r
def scene(i):
    n=EDGE[i+1]-EDGE[i];src=Image.open(ART[i]).convert('RGB');sw,sh=src.size
    bw=min(sw,sh*W/H);bh=bw*H/W;rng=np.random.default_rng(i+5)
    k,col,vel,size=MOTE[i];px=rng.random(k)*W;py=rng.random(k)*H;dep=rng.random(k)**1.6*.85+.15;ph=rng.random(k)*6.28
    fog=np.asarray(Image.fromarray((rng.random((7,14))*255).astype('u1')).resize((W*2//4,H//4),Image.BICUBIC).filter(ImageFilter.GaussianBlur(14)),np.float32)/255
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);vig=1-.42*np.clip(np.hypot((xx/W-.5)*1.25,(yy/H-.5)*1.2)-.32,0,1)**1.2
    vig*=1-.42*np.clip((yy/H-.74)/.26,0,1);flame={1:(.897,.80,.34),2:(.285,.22,.24)}.get(i)
    seal=None
    if i==3:
        s=Image.open('assets/ui/kohr-seal.webp').convert('RGBA').resize((270,270),Image.LANCZOS);seal=Image.new('RGBA',(620,470));seal.paste(s,(175,0),s)
        d=ImageDraw.Draw(seal);f=next(p for p in('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf','/System/Library/Fonts/Supplemental/Georgia Bold.ttf') if os.path.exists(p))
        t=lambda y,txt,z,c,sp_:(lambda F:(lambda w:[d.text((310-w/2+sum(F.getlength(q)+sp_ for q in txt[:j]),y),ch,font=F,fill=c) for j,ch in enumerate(txt)])(sum(F.getlength(q)+sp_ for q in txt)-sp_))(ImageFont.truetype(f,z))
        t(292,'KOH REFINE',68,(240,214,160,255),7);t(384,'THƯƠNG NGÔ KIẾM LỤC',23,(214,180,122,255),7)
        glow=Image.new('RGBA',seal.size,(0,0,0,0));glow.putalpha(seal.getchannel('A').filter(ImageFilter.GaussianBlur(13)).point(lambda v:int(v*.8)));seal=np.asarray(Image.alpha_composite(glow,seal),np.float32)
    enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-profile:v','high','-level','4.0','-pix_fmt','yuv420p','-crf','21','-preset','medium','-g','30',f'{TMP}/s{i}.mp4'],stdin=sp.PIPE)
    z0,z1,f0,f1=CAM[i]
    for q in range(n):
        t=q/FPS;u=q/(n-1);e=u*u*(3-2*u)*.35+u*.65;z=z0+(z1-z0)*e;w,h=bw/z,bh/z
        cx=(f0[0]+(f1[0]-f0[0])*e)*sw;cy=(f0[1]+(f1[1]-f0[1])*e)*sh;x=min(max(cx-w/2,0),sw-w);y=min(max(cy-h/2,0),sh-h)
        im=np.asarray(src.transform((W,H),Image.AFFINE,(w/W,0,x,0,h/H,y),Image.BICUBIC),np.float32).copy()
        o=int(t*9)%(W//4);fr=t*9%1;fg=fog[:,o:o+W//4]*(1-fr)+fog[:,o+1:o+1+W//4]*fr if o+1+W//4<=fog.shape[1] else fog[:,-W//4:]
        fg=np.asarray(Image.fromarray(fg).resize((W,H),Image.BILINEAR));a=(.17,.05,.07,.24)[i]*np.clip(fg*1.7-.55,0,1)*np.clip(yy/H*1.4-.25,0,1)
        im=im*(1-a[...,None])+np.array((128,142,184) if i in(0,3) else (120,128,120),np.float32)*a[...,None]
        if flame:
            fx=(flame[0]*sw-x)/w*W;fy=(flame[1]*sh-y)/h*H;k2=.10+.045*math.sin(t*11.3)+.035*math.sin(t*17.9+1)+.02*math.sin(t*31)
            im+=(np.exp(-((xx-fx)**2+(yy-fy)**2)/(2*(flame[2]*W*.42)**2))*k2*150)[...,None]*np.array((1,.62,.28),np.float32)
        mo=Image.new('L',(W,H));d=ImageDraw.Draw(mo)
        X=(px+vel[0]*t*dep*1.5+13*np.sin(t*.9+ph))%W;Y=(py+vel[1]*t*dep*1.5+7*np.sin(t*1.3+ph*2))%H
        for a1,b1,s1,p1 in zip(X,Y,dep,ph):
            r=size*(.45+s1);d.ellipse((a1-r,b1-r,a1+r,b1+r),fill=int(235*s1*(.62+.38*math.sin(t*2+p1))))
        im+=np.asarray(mo.filter(ImageFilter.GaussianBlur(1.1)),np.float32)[...,None]/255*np.array(col,np.float32)*.8
        im*=vig[...,None]
        if seal is not None:
            g=min(max((t-3.2)/1.3,0),1);g=g*g*(3-2*g)
            if g:
                y0,x0=190,130;m=seal[...,3:]/255*g;b=im[y0:y0+470,x0:x0+620];im[y0:y0+470,x0:x0+620]=b*(1-m)+seal[...,:3]*m
        im*=min(1,t/.4,(n-1-q)/FPS/(.7 if i==3 else .32))
        enc.stdin.write(np.clip(im,0,255).astype('u1').tobytes())
    enc.stdin.close();return enc.wait()
if __name__=='__main__':                              # --mux: reuse rendered scenes
    st=starts();print('voice at',st)
    if '--check' in sys.argv:sys.exit()
    assert all(e>.3 for _,e in st),'narration not found in source'
    if '--mux' not in sys.argv:
        with Pool(4) as p:assert not any(p.map(scene,range(4)))
    open(f'{TMP}/l.txt','w').write(''.join(f"file 's{i}.mp4'\n" for i in range(4)))
    X=.12;dur=[(EDGE[i+1]-EDGE[i])/FPS for i in range(4)]
    f=''.join(f'[1:a]atrim=start={max(0,st[i][0])}:duration={dur[i]+(X if i<3 else 0)},asetpts=PTS-STARTPTS[a{i}];' for i in range(4))
    f+=f'[a0][a1]acrossfade=d={X}[b1];[b1][a2]acrossfade=d={X}[b2];[b2][a3]acrossfade=d={X},afade=t=out:st={sum(dur)-.9}:d=0.9[a]'
    sp.run(['ffmpeg','-v','error','-y','-f','concat','-i',f'{TMP}/l.txt','-i',SRC,'-filter_complex',f,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',OUT],check=True)
