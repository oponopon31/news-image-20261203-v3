import math, random, glob, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
HERE=os.path.dirname(os.path.abspath(__file__))
# Local render only. Fonts are NOT in the repo. Georgia/Arial if installed (Windows),
# otherwise metric-compatible open fonts (Gelasio / Liberation Sans).
SANS=[r"C:\Windows\Fonts\arialbd.ttf","/Library/Fonts/Arial Bold.ttf","LiberationSans-Bold.ttf","DejaVuSans-Bold.ttf"]
SERIF=[r"C:\Windows\Fonts\georgiab.ttf","/Library/Fonts/Georgia Bold.ttf","Gelasio[[]wght[]].ttf","DejaVuSerif-Bold.ttf"]
_cache={}
def font(names,size):
    size=int(size);key=(tuple(names),size)
    if key in _cache:return _cache[key]
    for n in names:
        p=[n] if os.path.isfile(n) else glob.glob("/usr/share/fonts/**/"+n,recursive=True)
        if p:
            f=ImageFont.truetype(p[0],size)
            if "Gelasio" in p[0]:
                try:f.set_variation_by_name("Bold")
                except Exception:pass
            _cache[key]=f;return f
    sys.exit("No usable font found for %s - install Arial/Georgia or Liberation Sans/Gelasio"%names[0])
YEL="#F7B500"; DARK="#3A3A3C"; INK="#1B1B1D"
def wrap(d,t,f,w):
    L=[];c=""
    for wd in t.split():
        x=(c+" "+wd).strip()
        if d.textlength(x,font=f)<=w:c=x
        else:L.append(c);c=wd
    L.append(c);return L
def fit(d,t,w,maxl,start,minsz=16,names=SANS):
    s=start
    while s>minsz:
        f=font(names,s);L=wrap(d,t,f,w)
        if len(L)<=maxl and all(d.textlength(x,font=f)<=w for x in L):return f,L,s
        s-=1
    f=font(names,minsz);return f,wrap(d,t,f,w),minsz
def grad(d,box,top,bot):
    x0,y0,x1,y1=box
    for y in range(y0,y1):
        t=(y-y0)/max(1,y1-y0);d.line((x0,y,x1,y),fill=tuple(int(a+(b-a)*t) for a,b in zip(top,bot)))
# ---------- illustrations (600x600) ----------
def smoke(d,pts,c="#5A5D7A"):
    for x,y,r in pts:d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def burst(d,cx,cy,r,c1="#FF9F1C",c2="#FFD166"):
    for rr,c in ((r,c1),(r*0.6,c2)):
        pts=[]
        for i in range(16):
            a=math.radians(i*22.5);q=rr if i%2==0 else rr*0.55;pts.append((cx+q*math.cos(a),cy+q*math.sin(a)))
        d.polygon(pts,fill=c)
def ill(n):
    im=Image.new("RGB",(600,600));d=ImageDraw.Draw(im)
    if n==1:
        grad(d,(0,0,600,600),(43,45,91),(224,113,74));d.ellipse((90,300,230,440),fill="#F7B267")
        for x,w,h in [(20,70,200),(100,50,260),(470,90,230),(520,80,150)]:d.rectangle((x,600-h-40,x+w,600),fill="#1C1B3A")
        d.rectangle((150,230,470,560),fill="#2A2A55");d.rectangle((135,215,485,240),fill="#1C1B3A")
        for r in range(5):
            for c in range(8):d.rectangle((165+c*37,310+r*38,190+c*37,335+r*38),fill="#F7D56A" if (r*5+c*3)%4 else "#3B3B6B")
        d.rectangle((285,500,335,560),fill="#12122B")
        smoke(d,[(430,210,28),(455,170,34),(490,125,40),(530,85,46),(560,40,52)]);burst(d,418,235,34)
    if n==2:
        grad(d,(0,0,600,360),(30,40,90),(240,140,80));d.rectangle((0,360,600,600),fill="#1F4E79")
        for y in range(380,600,28):d.line((0,y,600,y),fill="#2E6DA4",width=3)
        d.polygon([(80,380),(520,380),(480,450),(130,450)],fill="#15202B");d.rectangle((140,330,300,380),fill="#C9C9C9");d.rectangle((330,345,430,380),fill="#B03A2E")
        burst(d,400,330,70);smoke(d,[(410,260,30),(440,215,36),(480,165,42)])
        for x,y in [(60,60),(170,30)]:
            d.line((x,y,x+130,y+120),fill="#FFFFFF",width=6);d.polygon([(x+130,y+120),(x+108,y+108),(x+120,y+96)],fill="#FF5A36")
    if n==3:
        grad(d,(0,0,600,600),(120,180,230),(225,238,242));d.polygon([(0,430),(180,330),(360,430),(480,360),(600,430),(600,600),(0,600)],fill="#6FA36F")
        d.rectangle((0,470,600,500),fill="#8A8A8A");d.rectangle((0,500,600,600),fill="#5E5E5E")
        d.rounded_rectangle((40,290,560,460),22,fill="#B03A2E");d.rectangle((40,370,560,392),fill="#F4E9CD")
        for i in range(6):d.rectangle((70+i*80,315,125+i*80,360),fill="#F4E9CD")
        d.rounded_rectangle((470,300,560,460),22,fill="#8E2B22")
        for x in (110,230,350,470):d.ellipse((x-24,440,x+24,488),fill="#222222")
        d.line((40,250,560,250),fill="#444444",width=4)
    if n==4:
        grad(d,(0,0,600,600),(120,60,50),(220,140,90))
        d.rectangle((210,130,390,600),fill="#2B1B17");d.polygon([(210,130),(300,70),(390,130)],fill="#1A100D")
        for r in range(8):
            for c in range(4):d.rectangle((228+c*40,160+r*50,250+c*40,190+r*50),fill="#F7D56A" if (r+c)%3 else "#4A3A33")
        for x,y in [(80,60),(150,150),(480,90),(520,200)]:
            d.line((x,y,x+50,y+90),fill="#FFFFFF",width=6);d.ellipse((x+40,y+80,x+62,y+102),fill="#FF9F1C")
        burst(d,300,150,40)
    if n==5:
        grad(d,(0,0,600,600),(12,16,40),(40,40,90))
        for x,y in [(60,80),(500,60),(300,40),(540,200),(90,220)]:d.regular_polygon((x,y,8),4,fill="#FFFFFF")
        for x,h in [(100,320),(230,380),(360,300)]:
            d.rectangle((x,600-h,x+70,600),fill="#2F3552")
            for k in range(0,h,50):d.line((x,600-h+k,x+70,600-h+k),fill="#4A5170",width=4)
        d.polygon([(265,220),(285,170),(300,205),(318,150),(335,220)],fill="#FF9F1C");d.polygon([(280,220),(300,185),(322,220)],fill="#FFD166")
        d.rectangle((460,470,580,600),fill="#3B4260")
    if n==6:
        grad(d,(0,0,600,600),(110,170,230),(210,230,240));d.polygon([(0,460),(160,360),(320,470),(450,380),(600,470),(600,600),(0,600)],fill="#3E7C4A")
        for x,w,h in [(60,70,90),(150,60,120),(380,70,100),(470,60,80)]:d.rectangle((x,540-h,x+w,540),fill="#B08968")
        d.ellipse((220,160,400,240),fill="#2F3A44");d.polygon([(400,190),(520,170),(520,185),(400,215)],fill="#2F3A44")
        d.line((230,140,390,140),fill="#2F3A44",width=8);d.line((310,140,310,160),fill="#2F3A44",width=6);d.line((250,255,370,255),fill="#2F3A44",width=6)
    return im
def circ(im,size):
    s=im.resize((size,size),Image.LANCZOS).convert("RGBA");m=Image.new("L",(size*3,size*3),0)
    ImageDraw.Draw(m).ellipse((0,0,size*3-1,size*3-1),fill=255);s.putalpha(m.resize((size,size),Image.LANCZOS));return s
# ---------- left page ----------
PW,PH=1000,1300
L=Image.new("RGBA",(PW,PH),"#FFFFFF");d=ImageDraw.Draw(L)
d.polygon([(400,0),(PW,0),(PW,PH),(670,PH)],fill=DARK)
d.ellipse((470,120,980,380),fill=YEL);d.ellipse((20,650,260,880),fill=YEL);d.ellipse((560,600,990,1030),fill=YEL)
def ringcirc(cx,cy,r,n):
    d.ellipse((cx-r-14,cy-r-14,cx+r+14,cy+r+14),fill=YEL);L.alpha_composite(circ(ill(n),2*r),(cx-r,cy-r))
ringcirc(570,520,340,1);ringcirc(330,285,140,4);ringcirc(765,930,140,3)
def badge(dd,cx,cy,r,n,fill=YEL,tc=INK):
    dd.ellipse((cx-r,cy-r,cx+r,cy+r),fill=fill);dd.text((cx,cy),str(n),font=font(SANS,r*1.15),fill=tc,anchor="mm")
def cap(dd,x,y,w,maxl,start,text,n,col,br=26,minsz=18):
    badge(dd,x+br,y+br+4,br,n);f,Ls,s=fit(dd,text,w-2*br-16,maxl,start,minsz)
    ty=y+br+4-len(Ls)*(s*1.12)/2
    for ln in Ls:dd.text((x+2*br+16,ty),ln,font=f,fill=col);ty+=s*1.12
cap(d,430,30,550,2,44,"Russia pounds Ukraine, 19 killed",1,"#FFFFFF",30)
cap(d,30,30,350,2,30,"Missile debris rains on Riyadh tower",2,INK,24)
cap(d,590,1090,400,2,34,"Kim ends first state visit to China",3,"#FFFFFF",24)
y=1160
for t,col in (("2026","#111111"),("3 DECEMBER","#3E3E40"),("THURSDAY","#6B6B6E")):
    f,_,s=fit(d,t,520,1,150,40,SERIF);d.text((44,y),t,font=f,fill=col,anchor="ls");y-=int(s*1.05)
d.rectangle((420,1190,PW,1250),fill=YEL);d.rectangle((460,1200,720,1240),fill="#FFFFFF");d.text((590,1220),"WORLD NEWS · 40",font=font(SANS,28),fill=INK,anchor="mm")
d.rectangle((40,1205,86,1245),fill="#C0392B");d.text((63,1225),"14",font=font(SANS,24),fill="#FFFFFF",anchor="mm")
# ---------- right page ----------
R=Image.new("RGBA",(PW,PH),DARK);r=ImageDraw.Draw(R)
rest=['NATO split on Ukraine intercepts', 'UAE quits Sudan peace Quad', 'Oil climbs a third day on Gulf attacks', 'Dollar hits a 21-month high', 'Bitcoin slips below $60,000', 'Nvidia chief faces Senate on chips', 'Papua riot toll rises to 10', 'Europa Clipper swings past Earth', 'Seoul admits martial-law failures', 'ISS crew tests muscle, cancer drugs', "Egypt sets terms for Israel's next govt", 'China drops denuclearisation talk on N. Korea', 'Two more tankers hit mines near Hormuz', 'Trump pardons boxer Joe Louis, posthumously', 'Burnham defends UK-EU deal in Commons', "Bennett blocks Eisenkot's minority govt path", 'US commits $126M to Philippine projects', 'Indonesia targets 6% growth in 2027', 'Rajya Sabha to vote on delimitation bills', 'World leaders arrive in Bali for New Asia Forum', 'Delta to launch Singapore-Seattle flights in 2027', 'SPM leak culprits must face court, says Zahid', 'MP warns against Papua and Kendari hoaxes', 'South Korea tightens crypto transfer reporting', 'Fonterra posts strong first-quarter profit', 'China services growth quickens; jobs fall', 'Japan services growth slows to six-month low', 'Gold and silver rebound on 3 December', 'Crypto market cap falls 3.5% to $2.06 trillion', "Tesla shareholders vote on Musk's $158bn pay", 'Clearing ageing cells cuts blood pressure in mice', 'Norway ousts Nobel Peace Prize chair', 'Trump clears Syria for US military aid', 'Denmark joins France nuclear deterrence pact', 'UK bans hospitals paying hacker ransoms', 'China plans rules for human-robot relationships', 'Tech giants urge urgent encryption upgrade']
r.text((40,50),"ALSO ON THURSDAY 3 DECEMBER",font=font(SANS,34),fill=YEL,anchor="lm")
cols=[rest[0:13],rest[13:25],rest[25:37]];n=4
for ci,its in enumerate(cols):
    x=40+ci*315
    for k,t in enumerate(its):
        yy=92+k*83;badge(r,x+13,yy+15,13,n);f,Ls,s=fit(r,t,290-36,3,23,13);ty=yy
        for ln in Ls:r.text((x+36,ty),ln,font=f,fill="#FFFFFF");ty+=s*1.1
        r.line((x,yy+77,x+290,yy+77),fill="#5A5A5E",width=2)
        n+=1
r.rectangle((0,1190,PW,1250),fill=YEL);r.text((40,1220),"Sources: Reuters · BBC · Al Jazeera · NASA · GOV.UK · Straits Times · IANS",font=font(SANS,20),fill=INK,anchor="lm")
r.rectangle((PW-86,1205,PW-40,1245),fill="#C0392B");r.text((PW-63,1225),"15",font=font(SANS,24),fill="#FFFFFF",anchor="mm")
# gutter shading
for img,side in ((L,1),(R,0)):
    sh=Image.new("RGBA",(PW,PH),(0,0,0,0));sd=ImageDraw.Draw(sh)
    for k in range(90):
        a=int(110*(1-k/90)**2);x=PW-1-k if side else k;sd.line((x,0,x,PH),fill=(0,0,0,a))
    img.alpha_composite(sh)
# ---------- scene ----------
S=1024
bg=Image.new("RGB",(S,S),"#D5C2C3");rnd=random.Random(3)
nz=Image.new("L",(10,10));nz.putdata([rnd.randint(120,140) for _ in range(100)]);nz=nz.resize((S,S),Image.BICUBIC)
bg=Image.blend(bg,Image.merge("RGB",(nz,nz,nz)),0.12).convert("RGBA")
def coeffs(dst,src):
    A=[];B=[]
    for (X,Y),(x,y) in zip(dst,src):
        A.append([X,Y,1,0,0,0,-X*x,-Y*x]);B.append(x);A.append([0,0,0,X,Y,1,-X*y,-Y*y]);B.append(y)
    return np.linalg.solve(np.array(A,float),np.array(B,float)).tolist()
QL=[(24,200),(510,186),(510,842),(24,834)];QR=[(510,186),(1000,206),(1000,826),(510,842)]
def warp(img,Q):
    m=img.resize((640,832),Image.LANCZOS);return m.transform((S,S),Image.PERSPECTIVE,coeffs(Q,[(0,0),(640,0),(640,832),(0,832)]),Image.BICUBIC)
poly=QL+[QR[1],QR[2]]
shd=Image.new("RGBA",(S,S),(0,0,0,0));ImageDraw.Draw(shd).polygon([(x,y+34) for x,y in [QL[0],QL[1],QR[1],QR[2],QL[3]]],fill=(0,0,0,150))
bg=Image.alpha_composite(bg,shd.filter(ImageFilter.GaussianBlur(22)))
ed=Image.new("RGBA",(S,S),(0,0,0,0));e=ImageDraw.Draw(ed)
for i in range(7,0,-1):
    e.polygon([(x,y+i*1.2) for x,y in [QL[0],QL[1],QR[1],QR[2],QL[3]]],fill="#F4F2EE",outline="#CFCBC4")
bg=Image.alpha_composite(bg,ed);bg=Image.alpha_composite(bg,warp(L,QL));bg=Image.alpha_composite(bg,warp(R,QR))
out=bg.convert("RGB");p=os.path.join(HERE,"entry.png");out.save(p,optimize=True);print(out.size,os.path.getsize(p))
