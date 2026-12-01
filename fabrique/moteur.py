# Moteur de rendu des carrousels Bouffeco (ne pas modifier sans tester)
from PIL import Image, ImageDraw, ImageFont
import os, re, sys
FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts')
ANTON=os.path.join(FD,'Anton-Regular.ttf')
INTER_M=os.path.join(FD,'Inter-Medium.otf')
INTER_B=os.path.join(FD,'Inter-Bold.otf')
W,H=1080,1350; BG=(10,10,10); WHITE=(255,255,255); GREY=(150,150,150)
BR={'fr':dict(handle='@bouffeco',a='BOUFF',b='ECO',acc=(232,176,35),swipe='SWIPE POUR PLUS  ›',follow='SUIS @BOUFFECO',tag='Le business de la bouffe, chaque jour',ph='PHOTO ICI'),
    'en':dict(handle='@grubeco',a='GRUB',b='ECO',acc=(166,206,57),swipe='SWIPE FOR MORE  ›',follow='FOLLOW @GRUBECO',tag='Food business news, every day',ph='PHOTO HERE')}
def F(p,s): return ImageFont.truetype(p,s)
def tokens(txt):
    out=[]; acc=False
    for part in re.split(r'(\*)',txt):
        if part=='*': acc=not acc; continue
        for w in [x for x in re.split(r'[ \t\n]+',part) if x]:
            out.append((w,acc))
    return out
def wrap(d,toks,font,maxw):
    lines=[[]]; sp=d.textlength(' ',font=font)
    for t in toks:
        trial=lines[-1]+[t]
        wdt=sum(d.textlength(w,font=font) for w,_ in trial)+sp*(len(trial)-1)
        if wdt>maxw and lines[-1]: lines.append([t])
        else: lines[-1]=trial
    return lines
def draw_rich(d,toks,fontpath,maxw,maxh,x0,y0,acc,col=WHITE,start=140,minsize=40,align='center',lh=1.08,maxlines=99):
    s=start
    while s>=minsize:
        f=F(fontpath,s); lines=wrap(d,toks,f,maxw)
        asc,desc=f.getmetrics(); lht=int((asc+desc)*lh)
        if len(lines)<=maxlines and lht*len(lines)<=maxh: break
        s-=4
    sp=d.textlength(' ',font=f); y=y0+(maxh-lht*len(lines))//2 if align=='center' else y0
    for ln in lines:
        wdt=sum(d.textlength(w,font=f) for w,_ in ln)+sp*(len(ln)-1)
        x=x0+(maxw-wdt)/2 if align=='center' else x0
        for w,a in ln:
            d.text((x,y),w,font=f,fill=acc if a else col); x+=d.textlength(w,font=f)+sp
        y+=lht
    return y
def wordmark(d,cx,y,br,size):
    f=F(ANTON,size); a,b=br['a'],br['b']
    w=d.textlength(a+b,font=f); x=cx-w/2
    d.text((x,y),a,font=f,fill=WHITE); d.text((x+d.textlength(a,font=f),y),b,font=f,fill=br['acc'])
    return w
def cover(text,br,photo_hint,transparent):
    im=Image.new('RGBA',(W,H),BG+(255,)); d=ImageDraw.Draw(im)
    PH=780
    if transparent:
        d.rectangle([0,0,W,PH],fill=(0,0,0,0))
    else:
        for y in range(PH):  # placeholder gradient
            v=int(45+25*y/PH); d.line([(0,y),(W,y)],fill=(v,v,v,255))
        f=F(INTER_B,34); t=br['ph']; d.text(((W-d.textlength(t,font=f))/2,300),t,font=f,fill=(200,200,200))
        f=F(INTER_M,28); d.text(((W-d.textlength(photo_hint,font=f))/2,350),photo_hint,font=f,fill=(170,170,170))
    # fade into black
    for i in range(160):
        a=int(255*(i/160)**1.6); y=PH-160+i
        d.line([(0,y),(W,y)],fill=BG+(a,))
    d.rectangle([0,PH,W,H],fill=BG+(255,))
    # wordmark with lines
    wm=wordmark(d,W/2,PH-10,br,46)
    ly=PH+20; d.line([(80,ly),(W/2-wm/2-24,ly)],fill=br['acc'],width=3); d.line([(W/2+wm/2+24,ly),(W-80,ly)],fill=br['acc'],width=3)
    draw_rich(d,tokens(text),ANTON,980,390,50,PH+75,br['acc'],start=150,maxlines=4,lh=1.02)
    f=F(INTER_B,28); t=br['swipe']; d.text(((W-d.textlength(t,font=f))/2,H-70),t,font=f,fill=GREY)
    return im
def inner(n,total,num,title,body,br):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    f=F(INTER_B,30); d.text((70,70),br['handle'],font=f,fill=GREY)
    t=f'{n}/{total}'; d.text((W-70-d.textlength(t,font=f),70),t,font=f,fill=GREY)
    d.rectangle([70,140,W-70,144],fill=br['acc'])
    f=F(ANTON,300); d.text((62,220),f'#{num}',font=f,fill=br['acc'])
    y=draw_rich(d,tokens(title),ANTON,940,300,70,620,br['acc'],start=110,minsize=56,align='left',lh=1.05,maxlines=3)
    draw_rich(d,tokens(body),INTER_M,940,H-140-(y+30),70,y+30,br['acc'],col=(225,225,225),start=58,minsize=34,align='left',lh=1.35)
    f=F(INTER_B,26); t=br['swipe']; d.text((W-70-d.textlength(t,font=f),H-90),t,font=f,fill=GREY)
    return im
