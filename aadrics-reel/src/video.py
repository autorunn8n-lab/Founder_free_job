"""Renders the final reel. Usage: python3 video.py [max_seconds_for_preview] [out.mp4]"""
import json, os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from plan import MASTER,ENDFILE,HERE
TL=json.load(open(os.path.join(HERE,"timeline.json")))
WORK=os.environ.get("WORK","/tmp/claude-0/s/713296511290/scratchpad/build")
AS=os.path.join(HERE,"..","assets"); os.makedirs(AS,exist_ok=True)
W,H,VH,FPS=1080,1920,1695,30
FB="/usr/share/fonts/opentype/inter/Inter-Bold.otf"; FS="/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
GOLD=(126,224,76,255); GREEN_D=(10,84,28,255)
total=TL["total"]; maxsec=float(sys.argv[1]) if len(sys.argv)>1 else total
out_mp4=sys.argv[2] if len(sys.argv)>2 else os.path.join(HERE,"..","Aadrics_Coco_Heaven_Reel_60s.mp4")
# ---------------- assets
lg=Image.open("/root/.claude/uploads/3d7a8b3f-d624-508f-a7eb-59e7640202f4/5a6319cc-image.png").convert("RGBA")
lg=lg.crop(lg.getchannel("A").point(lambda v:255 if v>8 else 0).getbbox())
LW=215; logo=lg.resize((LW,int(lg.height*LW/lg.width)),Image.LANCZOS); logo.save(f"{AS}/aadrics_logo_transparent.png")
sb=Image.open("/root/.claude/uploads/3d7a8b3f-d624-508f-a7eb-59e7640202f4/de34e784-image.png").convert("RGB")
boxes={"energy":(578,48,664,136),"shield":(920,28,1000,108),"hair":(244,664,330,750),"tooth":(578,616,664,702),"drop":(928,622,1012,706)}
ICON={}
for n,b in boxes.items():
    c=sb.crop(b); ca=np.array(c).astype(int)
    m=(ca[:,:,1]>ca[:,:,0]+20)&(ca[:,:,1]>ca[:,:,2]+20); rw=m.sum(1); core=np.where(rw>=0.8*rw.max())[0]
    xs=np.where(m[core[0]:core[-1]+1].any(0))[0]; x0,x1=xs.min(),xs.max()+1; d=x1-x0
    cx=(x0+x1)/2; cy=np.where(rw>3)[0].min()+d/2; r=d/2+1
    t=c.crop((int(round(cx-r)),int(round(cy-r)),int(round(cx+r)),int(round(cy+r))))
    S=8; big=t.resize((t.width*S,t.height*S),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=5,percent=80,threshold=2))
    inset=int(S*2.6); mk=Image.new("L",big.size,0); ImageDraw.Draw(mk).ellipse((inset,inset,big.width-1-inset,big.height-1-inset),fill=255)
    big=big.convert("RGBA"); big.putalpha(mk.filter(ImageFilter.GaussianBlur(1.5))); big=big.crop(big.getbbox())
    big.save(f"{AS}/icon_{n}.png"); ICON[n]=big
def make_coconut():
    S=8; N_=116*S; im=Image.new("RGBA",(N_,N_),(0,0,0,0)); g=np.zeros((N_,N_,4),np.uint8)
    yy,xx=np.mgrid[0:N_,0:N_]; rr=np.sqrt((xx-N_*0.42)**2+(yy-N_*0.35)**2)/(N_*0.75); k=np.clip(rr,0,1)
    g[...,0]=(120-70*k).astype(np.uint8); g[...,1]=(185-100*k).astype(np.uint8); g[...,2]=(20+0*k).astype(np.uint8); g[...,3]=255
    disc=Image.fromarray(g,"RGBA"); m=Image.new("L",(N_,N_),0); ImageDraw.Draw(m).ellipse((S*2,S*2,N_-S*2,N_-S*2),fill=255); disc.putalpha(m.filter(ImageFilter.GaussianBlur(1.5)))
    d=ImageDraw.Draw(disc); c=N_/2; r=N_*0.20; wcol=(255,255,255,255); lw=int(S*3.4)
    d.ellipse((c-r,c-r+S*7,c+r,c+r+S*7),outline=wcol,width=lw)
    for dx,dy in ((-0.06,0.0),(0.06,0.0),(0.0,0.085)): d.ellipse((c+dx*N_-S*2.2,c+S*7+dy*N_-S*2.2-S*3,c+dx*N_+S*2.2,c+S*7+dy*N_+S*2.2-S*3),fill=wcol)
    # leaves
    for ang,ln in ((-62,0.30),(-18,0.34),(28,0.28)):
        import math as _m; t=_m.radians(ang); bx,by=c,c+S*7-r; ex,ey=bx+_m.sin(t)*N_*ln,by-_m.cos(t)*N_*ln; nx,ny=_m.cos(t)*S*5,_m.sin(t)*S*5
        d.polygon([(bx,by),((bx+ex)/2+nx,(by+ey)/2+ny),(ex,ey),((bx+ex)/2-nx,(by+ey)/2-ny)],fill=wcol)
    return disc.crop(disc.getbbox())
ICON["coconut"]=make_coconut(); ICON["coconut"].save(f"{AS}/icon_coconut.png")
def font(p,s): return ImageFont.truetype(p,s)
# static layer
st=np.zeros((H,W,4),np.uint8)
yy=np.arange(H)[:,None]; a=np.clip((yy-1540)/(1745-1540),0,1)**1.4*0.93
st[...,0]=8;st[...,1]=60;st[...,2]=24; st[...,3]=(np.repeat(a,W,1)*255).astype(np.uint8)
static=Image.fromarray(st,"RGBA")
dr=ImageDraw.Draw(static)
glow=Image.new("RGBA",(W,H),(0,0,0,0)); LX,LY=W-LW-42,62
wh=Image.new("RGBA",logo.size,(255,255,255,255)); wh.putalpha(logo.getchannel("A").point(lambda v:int(v*0.9)))
gl=Image.new("RGBA",(W,H),(0,0,0,0)); gl.alpha_composite(wh,(LX,LY)); gl=gl.filter(ImageFilter.GaussianBlur(9))
ga=gl.getchannel("A").point(lambda v:min(255,int(v*1.15))); gl.putalpha(ga); static.alpha_composite(gl); static.alpha_composite(logo,(LX,LY))
# footer
wf=font(FS,44); txt="www.aadrics.com"
def spaced(drw,xy,text,f,fill,sp=1.5,anchor_center=True):
    ws=[drw.textlength(c,font=f) for c in text]; tw=sum(ws)+sp*(len(text)-1); x=xy[0]-tw/2 if anchor_center else xy[0]
    for c,w_ in zip(text,ws): drw.text((x,xy[1]),c,font=f,fill=fill); x+=w_+sp
    return tw
sh=Image.new("RGBA",(W,H),(0,0,0,0)); spaced(ImageDraw.Draw(sh),(W/2+2,1822),txt,wf,(0,0,0,170)); sh=sh.filter(ImageFilter.GaussianBlur(4)); static.alpha_composite(sh)
spaced(ImageDraw.Draw(static),(W/2,1820),txt,wf,(255,255,255,255))
dr=ImageDraw.Draw(static); dr.rounded_rectangle((W/2-46,1792,W/2+46,1795),radius=2,fill=(255,213,74,230))
static_bytes=static.tobytes()
# ---------------- subtitles
SUBF=font(FB,45); MAXW=800; KEY={"aadrics","lauric","acid","extra","virgin","cold-pressed","natural"}
def clean(w): return w.strip(".,!&").lower()
def sub_img(text):
    words=text.split(" "); sp=SUBF.getlength(" ")
    def wl(ws): return sum(SUBF.getlength(w) for w in ws)+sp*(len(ws)-1)
    if wl(words)<=MAXW: lines=[words]
    else:
        best=min(range(1,len(words)),key=lambda k:max(wl(words[:k]),wl(words[k:]))); lines=[words[:best],words[best:]]
        if max(wl(l) for l in lines)>MAXW+60: raise ValueError(text)
    lh=62; lw_=[sum(SUBF.getlength(w) for w in ln)+sp*(len(ln)-1) for ln in lines]
    pw=int(max(lw_)+68); ph=lh*len(lines)+32
    out=Image.new("RGBA",(pw+20,ph+20),(0,0,0,0))
    ImageDraw.Draw(out).rounded_rectangle((10,10,10+pw,10+ph),radius=30,fill=(6,22,10,150))
    shd=Image.new("RGBA",out.size,(0,0,0,0)); sd=ImageDraw.Draw(shd); d=ImageDraw.Draw(out)
    pos=[]
    for i,ln in enumerate(lines):
        x=10+(pw-lw_[i])/2; y=10+16+i*lh
        for w in ln:
            pos.append((x,y,w)); x+=SUBF.getlength(w)+sp
    for x,y,w in pos: sd.text((x+1.5,y+2.5),w,font=SUBF,fill=(0,0,0,210))
    out.alpha_composite(shd.filter(ImageFilter.GaussianBlur(2)))
    for x,y,w in pos: d.text((x,y),w,font=SUBF,fill=GOLD if clean(w) in KEY else (255,255,255,255))
    return out
SUBS=[]  # (t0,t1,img)
for s in TL["scenes"]:
    for c in s["ch"]: SUBS.append((c["show0"],min(c["show1"],s["T"]+s["L"]-0.35),sub_img(c["text"])))
# ---------------- icons
LABF=font(FB,31)
def item_img(key,label):
    ic=ICON[key].resize((116,116),Image.LANCZOS)
    words=label.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if LABF.getlength(t)>250 and cur: lines.append(cur); cur=w
        else: cur=t
    lines.append(cur); lh=38; Wd=290; Ht=116+8+lh*len(lines)+14
    im=Image.new("RGBA",(Wd,Ht),(0,0,0,0)); 
    shd=Image.new("RGBA",(Wd,Ht),(0,0,0,0)); shd.alpha_composite(ic,((Wd-116)//2+2,6)); a=shd.getchannel("A").point(lambda v:int(v*.5)); shd=Image.new("RGBA",(Wd,Ht),(0,0,0,255)); shd.putalpha(Image.new("L",(Wd,Ht),0)); 
    im.alpha_composite(ic,((Wd-116)//2,4)); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        d.text((Wd/2,4+116+8+i*lh),l,font=LABF,fill=GREEN_D,anchor="mt",stroke_width=5,stroke_fill=(255,255,255,235))
    return im
def wordtime(s,key):
    for w,a,b in s["words"]:
        if w==key: return a
    raise KeyError(key)
ITEMS=[]  # (t0,t1,img,cx,y)
for s in TL["scenes"]:
    for k,(key,label,trig) in enumerate(s["icons"]):
        t0=s["T"]+s["hold_head"]+0.3 if trig==0 else wordtime(s,trig)-0.1
        ITEMS.append((t0,s["T"]+s["L"]-TL["D"]-0.3,item_img(key,label),W-42-145,200+k*205))
# ---------------- effects
TRANS=[]  # (center,kind)
kinds=["none","sweep_green","none","ripple","none","sweep_warm","none","sweep_warm"]
allsc=TL["scenes"]+[TL["ending"]]
for i in range(8): TRANS.append((allsc[i+1]["T"]+TL["D"]/2,kinds[i]))
GX,GY=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
U_=(GX*0.55+GY*0.45)/(W*0.55+H*0.45)
def sweep_layer(p,col=(190,245,120)):
    c=-0.25+1.5*p; al=np.exp(-((U_-c)/0.11)**2)*0.5*math.sin(math.pi*min(max(p,0),1))
    arr=np.zeros((H,W,4),np.uint8); arr[...,0],arr[...,1],arr[...,2]=col;arr[...,3]=(al*255).astype(np.uint8)
    return Image.fromarray(arr,"RGBA")
def ripple_layer(p):
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    for k,dl in enumerate((0,0.14)):
        q=p-dl
        if 0<q<1:
            r=120+950*q; a=int(150*(1-q)**1.3); d.ellipse((W/2-r,830-r,W/2+r,830+r),outline=(220,255,235,a),width=max(2,int(16*(1-q))+2))
    return lay.filter(ImageFilter.GaussianBlur(2.5))
def ease_back(p): c1=1.2;c3=c1+1;return 1+c3*(p-1)**3+c1*(p-1)**2
# ---------------- frame generator
def frames():
    nfr=int(maxsec*FPS)
    for n in range(nfr):
        t=n/FPS; fr=None
        def base():
            nonlocal fr
            if fr is None: fr=Image.frombytes("RGBA",(W,H),static_bytes)
            return fr
        for (c,k) in TRANS:
            if k=="none": continue
            dur=0.9 if k.startswith("sweep") else 0.9; p=(t-(c-dur/2))/dur
            if 0<=p<=1: base().alpha_composite(sweep_layer(p,(120,240,70)) if k=="sweep_green" else sweep_layer(p,(255,236,175)) if k=="sweep_warm" else ripple_layer(p))
        for (t0,t1,im,cx,y) in ITEMS:
            if t0-0.01<=t<=t1+0.3:
                p=min(max((t-t0)/0.45,0),1); op=p*min(max((t1+0.3-t)/0.3,0),1)
                if op<=0: continue
                sc=0.72+0.28*ease_back(p); w2=max(2,int(im.width*sc)); h2=max(2,int(im.height*sc))
                it=im.resize((w2,h2),Image.LANCZOS); al=it.getchannel("A").point(lambda v:int(v*op)); it.putalpha(al)
                fy=3*math.sin(2*math.pi*(t-t0)*0.55)
                base().alpha_composite(it,(int(cx-w2/2),int(y+fy+(im.height-h2)/2)))
        for (t0,t1,im) in SUBS:
            if t0<=t<=t1:
                pin=min(max((t-t0)/0.12,0),1); pout=min(max((t1-t)/0.10,0),1); op=pin*pout
                it=im.copy(); it.putalpha(it.getchannel("A").point(lambda v:int(v*op)))
                yb=1742+int(8*(1-pin)); base().alpha_composite(it,(int((W-im.width)/2),yb-im.height+10))
        yield (fr.tobytes() if fr is not None else static_bytes)
# ---------------- ffmpeg
inputs=[]; flt=[]
for k,s in enumerate(TL["scenes"]):
    inputs+=["-ss",f"{s['a']:.3f}","-t",f"{s['b']-s['a']:.3f}","-i",MASTER]
    zin=f"(t/{s['L']:.3f})"; Z=0.04; zexpr=f"(1-{zin})" if s["id"]==7 else zin
    pads=""
    if s["hold_head"]>0.001 or s["hold_tail"]>0.001: pads=f"tpad=start_mode=clone:start_duration={s['hold_head']:.3f}:stop_mode=clone:stop_duration={s['hold_tail']:.3f},"
    flt.append(f"[{k}:v]setpts=(PTS-STARTPTS)/{s['speed']:.4f},fps=30,crop=1080:1630:0:56,scale=-2:1695,crop=1080:1695,{pads}"
               f"scale=w='trunc(1080*(1+{Z}*{zexpr})/2)*2':h=-2:eval=frame:flags=bicubic,crop=1080:1695,eq=saturation=1.08:contrast=1.04:gamma_r=1.02:gamma_b=0.97,setsar=1,format=yuv420p[v{s['id']}]")
inputs+=["-ss","0","-t",f"{TL['ending']['L']:.3f}","-i",ENDFILE]
e=TL["ending"]
flt.append(f"[8:v]setpts=PTS-STARTPTS,fps=30,scale=1080:1695:force_original_aspect_ratio=increase,crop=1080:1695,scale=w='trunc(1080*(1+0.05*(t/{e['L']:.3f}))/2)*2':h=-2:eval=frame:flags=bicubic,crop=1080:1695,eq=saturation=1.06:contrast=1.03,setsar=1,format=yuv420p[v9]")
trans=["fade","fade","fadeslow","distance","smoothleft","fade","fade","fade"]
prev="v1"
for k in range(8):
    nxt=f"v{k+2}"; off=allsc[k+1]["T"]; outl=f"x{k+1}"
    flt.append(f"[{prev}][{nxt}]xfade=transition={trans[k]}:duration={TL['D']}:offset={off:.3f}[{outl}]"); prev=outl
flt.append(f"[{prev}]pad=1080:1920:0:0:color=0x083c18[base]")
flt.append(f"[9:v]format=rgba[ovl]")
flt.append(f"[base][ovl]overlay=0:0:format=auto:shortest=1,fade=t=in:st=0:d=0.5,fade=t=out:st={total-0.5:.2f}:d=0.5[vout]")
dur=min(maxsec,total)
cmd=["ffmpeg","-y","-hide_banner","-loglevel","error"]+inputs+["-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{WORK}/mix.wav",
  "-filter_complex",";".join(flt),"-map","[vout]","-map","10:a","-t",f"{dur:.2f}","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-r","30",
  "-af",f"loudnorm=I=-15:TP=-1.5:LRA=9,afade=t=out:st={total-3.0:.2f}:d=3.0","-c:a","aac","-b:a","192k","-ar","44100","-movflags","+faststart",out_mp4]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
    for i,b in enumerate(frames()):
        p.stdin.write(b)
        if i%150==0: print("frame",i,flush=True)
finally:
    p.stdin.close()
p.wait(); print("done",out_mp4,p.returncode)
