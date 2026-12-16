"""Copertina automatica VITAFORTE (stile Bottega): fotogramma pulito + titolo su strisce di carta + VITAFORTE.
Uso: python3 copertina.py base.mp4 SECONDI uscita.jpg "riga 1" "riga 2" "*riga in terracotta"
Formato 1080x1920; tutto il testo sta nel riquadro centrale 1080x1440 (y 240-1680), che resta visibile nelle griglie."""
import sys, os, subprocess, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import importlib.util as iu
s=iu.spec_from_file_location('b',os.path.join(os.path.dirname(os.path.abspath(__file__)),'monta_c04.py')); b=iu.module_from_spec(s); s.loader.exec_module(b)
def strip(txt, size, col, seed, maxw=940):
    r=random.Random(seed); d0=ImageDraw.Draw(Image.new('L',(1,1)))
    f=b.F(size)
    while d0.textlength(txt,font=f)+110>maxw: size-=4; f=b.F(size)
    w,h,m=int(d0.textlength(txt,font=f)+110),int(size*1.62),30
    im=Image.new('RGBA',(w+2*m,h+2*m),(0,0,0,0)); p=b.torn_poly(m,m,m+w,m+h,r)
    sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).polygon([(x+7,y+11) for x,y in p],fill=120)
    im.paste((40,30,20,255),(0,0),sh.filter(ImageFilter.GaussianBlur(8)))
    mk=Image.new('L',im.size,0); ImageDraw.Draw(mk).polygon(p,fill=255)
    g=b.grain(*im.size); pa=Image.blend(Image.new('RGB',im.size,b.PAPER),Image.merge('RGB',(g,g,g)),.06); im.paste(pa,(0,0),mk)
    ImageDraw.Draw(im).text((m+55,m+h*.5),txt,font=f,fill=col+(255,),anchor='lm')
    return im.rotate(r.uniform(-1.6,1.6),expand=True,resample=Image.BICUBIC)
v,t,out,*righe=sys.argv[1:]
subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',t,'-i',v,'-frames:v','1','_f.png'],check=True)
fr=Image.open('_f.png').convert('RGBA'); W,H=fr.size
# il soggetto scende per lasciare posto al titolo (il cielo di carta si prolunga in alto)
dy=230; c=Image.new('RGBA',fr.size); c.paste(fr.crop((0,0,W,dy)).transpose(Image.FLIP_TOP_BOTTOM),(0,0)); c.paste(fr.crop((0,0,W,H-dy)),(0,dy)); fr=c
y=262
for i,x in enumerate(righe):
    k=x.startswith('*'); im=strip(x.lstrip('*'),120 if k else 84,b.TERRA if k else b.INK,50+i)
    fr.alpha_composite(im,((W-im.width)//2,y)); y+=im.height-60
im=strip('VITAFORTE',46,b.INK,9); fr.alpha_composite(im,((W-im.width)//2,1545))
fr.convert('RGB').save(out,quality=90)
