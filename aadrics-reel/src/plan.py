"""Timeline plan (60 s edit built from the 8 scenes of the uploaded master video). Run: python3 plan.py -> timeline.json"""
import json, os, re
HERE=os.path.dirname(os.path.abspath(__file__))
MASTER="/root/.claude/uploads/3d7a8b3f-d624-508f-a7eb-59e7640202f4/86e85823-1796928393003917.mov"
CUTS=[0,8.433,15.7,23.2,31.6,39.167,49.167,59.167,69.167]   # scene boundaries in the master (scene 9 = product-only clip, unused)
VAD_END={1:8.1,2:15.63,3:23.2,4:30.6,5:38.75,6:48.67,7:57.77,8:68.07}
D=0.45; TARGET=60.0; END_HOLD=0.9; PAD=0.55
SCENES=[
 dict(id=1,chunks=["Discover the natural goodness","of Aadrics Extra Virgin Coconut Oil,","inspired by the purity","and traditions of Kerala!"],icons=[("coconut","Pure & Natural",0)]),
 dict(id=2,chunks=["Naturally rich in medium-chain fatty acids,","Aadrics provides a source of quick energy","for your active lifestyle."],icons=[("energy","Quick Energy",0)]),
 dict(id=3,chunks=["With naturally occurring lauric acid,","Aadrics offers fatty acids known","for their antimicrobial properties."],icons=[("shield","Natural Antimicrobial Support",0)]),
 dict(id=4,chunks=["Give your skin natural moisture","and your hair nourishing care","with the goodness of Aadrics","Extra Virgin Coconut Oil."],icons=[("hair","Skin & Hair Care",0)]),
 dict(id=5,chunks=["Bring back the traditional wellness ritual","of oil pulling with Aadrics,","as part of your everyday oral care routine."],icons=[("tooth","Oral Hygiene",0)]),
 dict(id=6,pre=1.3,chunks=["Add a little Aadrics to your meals.","Its natural fats help your body absorb","essential fat-soluble vitamins A, D, E and K."],icons=[("drop","Better Nutrient Absorption",0)]),
 dict(id=7,chunks=["From everyday energy to skin, hair and nutrition,","discover the many uses","of one natural ingredient."],
      icons=[("energy","Energy Support","energy"),("hair","Skin & Hair Care","skin"),("drop","Better Nutrient Absorption","nutrition")]),
 dict(id=8,chunks=["Aadrics Extra Virgin Coconut Oil.","Pure. Natural. Cold-Pressed.","Bring home the goodness of Kerala!"],icons=[]),
]
def toks(s): return re.sub(r"[-]"," ",re.sub(r"[.,!&]","",s)).lower().split()
align={int(k):v for k,v in json.load(open(os.path.join(HERE,"align_master.json"))).items()}
def layout(sp):
    out=[]; T=0.0
    for s in SCENES:
        i=s["id"]; ws=align[i]; sp0=ws[0][1]; sp1=min(ws[-1][2],VAD_END[i]); lo,hi=CUTS[i-1]+0.04,CUTS[i]-0.04
        a=max(lo,sp0-(s["pre"] if "pre" in s else PAD*sp)); hh=max(0.0,PAD-(sp0-a)/sp) if "pre" not in s else 0.0
        b=min(hi,sp1+PAD*sp); ht=max(0.0,PAD-(b-sp1)/sp)
        L=hh+(b-a)/sp+ht
        out.append(dict(s,a=a,b=b,speed=sp,hold_head=hh,hold_tail=ht,L=L,T=T,sp0=sp0,sp1=sp1)); T+=L-D
    total=T+D
    return out,total
lo_,hi_=1.0,1.4
for _ in range(50):
    mid=(lo_+hi_)/2; _,tot=layout(mid)
    if tot>TARGET-END_HOLD: lo_=mid
    else: hi_=mid
sp=(lo_+hi_)/2; scenes,tot=layout(sp)
for s in scenes:
    ws=align[s["id"]]; alltok=[t for c in s["chunks"] for t in toks(c)]; assert len(ws)==len(alltok),(s["id"])
    def tl(x): return s["T"]+s["hold_head"]+(min(max(x,s["a"]),s["b"])-s["a"])/sp
    words=[(t,tl(x),tl(min(y,s["sp1"]))) for t,(w,x,y) in zip(alltok,ws)]
    s["words"]=words; k=0; ch=[]
    for c in s["chunks"]:
        n=len(toks(c)); ch.append(dict(text=c,t0=words[k][1],t1=words[k+n-1][2])); k+=n
    for i,c in enumerate(ch):
        c["show0"]=max(s["T"]+0.2,c["t0"]-0.06); c["show1"]=(ch[i+1]["t0"]-0.08) if i+1<len(ch) else c["t1"]+0.35
    s["ch"]=ch
ENDFILE="/root/.claude/uploads/3d7a8b3f-d624-508f-a7eb-59e7640202f4/6eb5797f-authenticated_video_9a318a50a263d925faf7690fc5bc5da0a25d0f5860a381c31234831a594c4332.mov"
ENDLEN=8.0
ending=dict(id=9,a=0.0,b=ENDLEN,speed=1.0,T=scenes[-1]["T"]+scenes[-1]["L"]-D,L=ENDLEN)
total=ending["T"]+ending["L"]
end=dict(T=scenes[-1]["words"][-1][2]+0.12)
if __name__=="__main__":
    json.dump(dict(scenes=scenes,ending=ending,end=end,total=total,D=D,speed=sp),open(os.path.join(HERE,"timeline.json"),"w"),indent=1)
    print("speed",round(sp,3),"total",round(total,3))
    for s in scenes: print(s["id"],"T",round(s["T"],2),"L",round(s["L"],2),"hh",round(s["hold_head"],2),"ht",round(s["hold_tail"],2),"speech",round(s["words"][0][1],2),"-",round(s["words"][-1][2],2),"src",round(s["a"],2),round(s["b"],2))
