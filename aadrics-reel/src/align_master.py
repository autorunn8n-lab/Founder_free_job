"""Forced-aligns each scene's script to the master video's audio -> align_master.json (times in master seconds)."""
import json, wave, sys, os
from pocketsphinx import Decoder
HERE=os.path.dirname(os.path.abspath(__file__))
CUTS=[0,8.433,15.7,23.2,31.6,39.167,49.167,59.167,69.167]
TXT={1:"discover the natural goodness of aadrics extra virgin coconut oil inspired by the purity and traditions of kerala",
2:"naturally rich in medium chain fatty acids aadrics provides a source of quick energy for your active lifestyle",
3:"with naturally occurring lauric acid aadrics offers fatty acids known for their antimicrobial properties",
4:"give your skin natural moisture and your hair nourishing care with the goodness of aadrics extra virgin coconut oil",
5:"bring back the traditional wellness ritual of oil pulling with aadrics as part of your everyday oral care routine",
6:"add a little aadrics to your meals its natural fats help your body absorb essential fat soluble vitamins a d e and k",
7:"from everyday energy to skin hair and nutrition discover the many uses of one natural ingredient",
8:"aadrics extra virgin coconut oil pure natural cold pressed bring home the goodness of kerala"}
wav=sys.argv[1]; w=wave.open(wav); sr=w.getframerate(); data=w.readframes(w.getnframes())
out={}
for i in range(1,9):
    a,b=CUTS[i-1],CUTS[i]; seg=data[int(a*sr)*2:int(b*sr)*2]
    d=Decoder(samprate=sr,loglevel="FATAL")
    for wd,p in {"aadrics":"AA D R IH K S","kerala":"K EH R AH L AH","lauric":"L AO R IH K","occurring":"AH K ER IH NG","antimicrobial":"AE N T IY M AY K R OW B IY AH L","properties":"P R AA P ER T IY Z"}.items():
        try: d.add_word(wd,p,False)
        except Exception: pass
    try: d.set_align_text(TXT[i])
    except Exception as e:
        print(i,'ALIGN SETUP FAILED',[x for x in TXT[i].split() if d.lookup_word(x) is None]); continue
    d.start_utt(); d.process_raw(seg,False,True); d.end_utt()
    sg=d.seg()
    if sg is None: print(i,"FAILED"); continue
    ws=[(s.word,a+s.start_frame/100,a+s.end_frame/100) for s in sg if s.word not in("<s>","</s>","<sil>","[NOISE]","[SPEECH]") and not s.word.startswith("++")]
    out[i]=ws; print(i,len(TXT[i].split()),len(ws),[round(ws[0][1],2),round(ws[-1][2],2)])
json.dump(out,open(os.path.join(HERE,"align_master.json"),"w"))
