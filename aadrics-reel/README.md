# Aadrics Coco Heaven – 9:16 Reel (60 s edit + product ending)

- `Aadrics_Coco_Heaven_Reel_with_ending.mp4` – current edit (60 s scenes 1–8 + 8 s product ending = 66.65 s)
- `Aadrics_Coco_Heaven_Reel_60s.mp4` – previous 60.0 s version without the ending clip
- `Aadrics_Coco_Heaven_Reel.mp4` – earlier 56 s version (superseded)
- `src/` – build scripts: `align_master.py` (word alignment) → `plan.py` (timeline) → `audio.py` (mix) → `video.py` (render)
- `assets/` – transparent logo + icons (captured from the storyboard; Scene 1 coconut icon drawn in the same style)

Source: the 79 s master video (scenes 1–8 in order). Its last 10 s, a product-only clip, is deliberately not used.
Rebuild (from `src/`): `python3 align_master.py <master_audio_16k.wav> && python3 plan.py && python3 audio.py && python3 video.py`
