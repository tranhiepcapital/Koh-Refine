# python3 design/icons.py seal.png  → web logo and app icons
import sys
from PIL import Image
src=Image.open(sys.argv[1]).convert('RGBA');box=src.getbbox();src=src.crop(box)
s=max(src.size);sq=Image.new('RGBA',(s,s));sq.paste(src,((s-src.width)//2,(s-src.height)//2),src)
sq.resize((640,640),Image.LANCZOS).save('assets/ui/kohr-seal.webp',quality=88,method=6)
def icon(n,pad=.06):
    m=n*4 if n<64 else n;c=Image.new('RGBA',(m,m),(13,12,17,255));k=int(m*(1-2*pad));t=sq.resize((k,k),Image.LANCZOS);c.paste(t,((m-k)//2,)*2,t);return c.resize((n,n),Image.LANCZOS)
for n in(32,180,192,512):icon(n,.0 if n<64 else .07).convert('RGB').save(f'gate-{n}.png',optimize=True)
icon(48,0).save('favicon.ico',sizes=[(16,16),(32,32),(48,48)])
