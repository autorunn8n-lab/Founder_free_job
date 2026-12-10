# Aadrics Coco Heaven – 9:16 Reel build

- `Aadrics_Coco_Heaven_Reel.mp4` – final edit (1080×1920, 30 fps, H.264 + AAC)
- `src/plan.py` timeline · `src/audio.py` dialogue/music/SFX mix · `src/video.py` render (overlays, transitions)
- `assets/` – transparent logo + the 5 icons captured from the storyboard

## Adding the Scene 1 voice-over
The Scene 1 line was generated in ElevenLabs (flow iHPZ6f94zLtx9J9MYs4j, voice "RS Educational", 8.08 s) but could not be downloaded
from the sandbox. Download that MP3, save it as `src/vo1.mp3`, then run (from `src/`):

    python3 plan.py && python3 audio.py && python3 video.py

Subtitles for Scene 1 are already timed to that exact take.
