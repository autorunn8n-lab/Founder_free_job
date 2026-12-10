"""Timeline plan for the Aadrics reel. Run: python3 plan.py  -> timeline.json"""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
U="/root/.claude/uploads/3d7a8b3f-d624-508f-a7eb-59e7640202f4/"
CLIPS={1:"0687b5c4-authenticated_video_19f616e27b72f0dea32056c6e01860f7082d1f856d49ea91739d61ba1fe0ce0d.mov",
2:"0ef0d138-authenticated_video_94b69c047de7ebe79ec6b99ae5c3b8b1404664c24c278df63c13e7bbec202494.mov",
3:"31ddc2cb-authenticated_video_e3d50f29146f1fcb6ac553f99f24d0ef20b4e05ebed15aad36c25d272daf2516.mov",
4:"54a1f6c1-authenticated_video_70d3767b8139f204d08dd560ae73120555ed5f490431f589bc61bd4b38307821.mov",
5:"982e5020-authenticated_video_9a318a50a263d925faf7690fc5bc5da0a25d0f5860a381c31234831a594c4332.mov",
6:"ba1d0d50-authenticated_video_8eb13bffbf39add79b47dd0e85f32bfc7d38d0f05b862a65c49ebce1d068b159.mov",
7:"daa776ba-authenticated_video_865a6f07b48cb95341266ea6a634f24cd73686a6c319307b9b0e4021c2813299.mov",
8:"f81b828d-authenticated_video_434f4a0c6891db9535f16ec1507a1702592ad1f6c6c5ec25c5fdaa34d79207e5.mov"}
DUR={1:9.98,2:7.59,3:9.98,4:8.4,5:9.98,6:9.98,7:7.5,8:9.98}
SPEED=1.2; VO_SPEED=1.15; D=0.5
VO1_WORDS=[("Discover",0,.56),("the",.6,.64),("natural",.8,1.2),("goodness",1.28,1.76),("of",1.84,1.92),("Aadrics",2.08,2.56),("Extra",2.64,2.96),("Virgin",3.04,3.36),("Coconut",3.44,3.84),("Oil,",3.92,4.56),("inspired",4.72,5.2),("by",5.28,5.36),("the",5.4,5.44),("purity",5.6,6.16),("and",6.24,6.4),("traditions",6.48,7.12),("of",7.2,7.28),("Kerala!",7.44,8.16)]
VO1_LEN=8.08; VO1_DELAY=0.35
# scene: id, clip, speech(start,end) in source secs, chunks (display text), icon spec
SCENES=[
 dict(id=1,clip=5,chunks=["Discover the natural goodness","of Aadrics Extra Virgin Coconut Oil,","inspired by the purity","and traditions of Kerala!"],icons=[]),
 dict(id=2,clip=3,sp=(0.7,8.6),chunks=["Naturally rich in medium-chain fatty acids,","Aadrics provides a source of quick energy","for your active lifestyle."],icons=[("energy","Quick Energy",0)]),
 dict(id=3,clip=7,sp=(0.3,7.5),chunks=["With naturally occurring lauric acid,","Aadrics offers fatty acids known","for their antimicrobial properties."],icons=[("shield","Natural Antimicrobial Support",0)]),
 dict(id=4,clip=4,sp=(0.4,7.4),chunks=["Give your skin natural moisture","and your hair nourishing care","with the goodness of Aadrics","Extra Virgin Coconut Oil."],icons=[("hair","Skin & Hair Care",0)]),
 dict(id=5,clip=2,sp=(0.6,7.05),chunks=["Bring back the traditional wellness ritual","of oil pulling with Aadrics,","as part of your everyday oral care routine."],icons=[("tooth","Oral Hygiene",0)]),
 dict(id=6,clip=8,sp=(1.6,9.55),a=0.4,chunks=["Add a little Aadrics to your meals.","Its natural fats help your body absorb","essential fat-soluble vitamins A, D, E and K."],icons=[("drop","Better Nutrient Absorption",0)]),
 dict(id=7,clip=1,sp=(0.45,8.65),chunks=["From everyday energy to skin, hair and nutrition,","discover the many uses","of one natural ingredient."],
      icons=[("energy","Energy Support","energy"),("hair","Skin & Hair Care","skin"),("drop","Better Nutrient Absorption","nutrition")]),
 dict(id=8,clip=6,sp=(0.55,8.95),chunks=["Aadrics Extra Virgin Coconut Oil.","Pure. Natural. Cold-Pressed.","Bring home the goodness of Kerala!"],icons=[]),
]
import re
def toks(s): return [w for w in re.sub(r"[-]"," ",re.sub(r"[.,!&]","",s)).lower().split()]
align=json.load(open(os.path.join(HERE,"align.json")))
def build():
    T=0.0; out=[]
    for s in SCENES:
        s=dict(s)
        if s["id"]==1:
            s["a"]=0.0; s["speed"]=1.0
            L=VO1_DELAY+VO1_LEN/VO_SPEED+0.45; s["b"]=L
            words=[(w,T+VO1_DELAY+a/VO_SPEED,T+VO1_DELAY+b/VO_SPEED) for w,a,b in VO1_WORDS]
        else:
            a=s.get("a",max(0.0,s["sp"][0]-0.4)); b=min(DUR[s["clip"]],s["sp"][1]+0.5)
            s["a"]=a;s["b"]=b;s["speed"]=SPEED;L=(b-a)/SPEED
            ws=align.get(str(s["id"]))
            alltok=[t for c in s["chunks"] for t in toks(c)]
            if ws and len(ws)==len(alltok):
                words=[(t,T+(x-a)/SPEED,T+(y-a)/SPEED) for t,(w,x,y) in zip(alltok,ws)]
            else: # proportional fallback over speech span
                sp0,sp1=s["sp"]; wl=[len(t)+1.5 for t in alltok]; tot=sum(wl); c=sp0; words=[]
                for t,l in zip(alltok,wl):
                    d=(sp1-sp0)*l/tot; words.append((t,T+(c-a)/SPEED,T+(c+d-a)/SPEED)); c+=d
        s["T"]=T; s["L"]=L; s["words"]=words
        # chunk timing
        k=0; ch=[]
        for c in s["chunks"]:
            n=len(toks(c)); ch.append(dict(text=c,t0=words[k][1],t1=words[k+n-1][2])); k+=n
        assert k==len(words),(s["id"],k,len(words))
        for i,c in enumerate(ch):
            c["show0"]=max(T+0.15,c["t0"]-0.06)
            c["show1"]=(ch[i+1]["t0"]-0.06-0.02) if i+1<len(ch) else c["t1"]+0.35
        s["ch"]=ch
        out.append(s); T+=L-D
    end=dict(id=9,clip=5,a=7.6,b=10.0,speed=0.8,T=T,L=2.4/0.8)
    total=T+end["L"]
    return out,end,total
if __name__=="__main__":
    sc,end,total=build()
    json.dump(dict(scenes=sc,end=end,total=total),open(os.path.join(HERE,"timeline.json"),"w"),indent=1)
    for s in sc: print(s["id"],round(s["T"],2),round(s["L"],2),[round(c["show0"],2) for c in s["ch"]])
    print("end",round(end["T"],2),"total",round(total,2))
