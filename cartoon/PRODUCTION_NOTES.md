# Production plan — pilot «Нано-поисковик чермета» (Гараж №404)

Format: 9:16, 1080x1920, 30 fps, 45 s. Source of truth: `scenes/pilot_manifest.json`
(synced verbatim with the final script). Style/voice anchors live in the manifest.

## Pipeline phases (each leaves a watchable artifact)

1. **Brief & script** — done. Script is fixed; all dialogue locked verbatim.
2. **Assets** — done. Character sheets and 5 keyframes in `assets/`
   (`characters_sheet_v2.png`, `kf1_lekha_desk.png` … `kf5_chaos_wide.png`),
   converted from the user's reference JPGs, unified 2D style, 1536x2752.
3. **Manifest + TTS script** — done. `scenes/pilot_manifest.json` and
   `audio/tts_script.md` carry identical timings (7/8/10/10/10 s) and lines.
4. **Animatic** — done. `bash cartoon/build_animatic.sh` renders each keyframe
   (crop to 9:16, zoom-pan, camera shake in scene 5, fade to black at 0:43) into
   `output/pilot_animatic.mp4`. Verified: 1080x1920, 30 fps, exactly 45.000 s,
   frame at 0:44 is fully black.
5. **Audio mix (next)** — vo/SFX per `audio/tts_script.md` cue sheet are written
   for an external TTS/SFX tool. When WAV/MP3 stems are supplied, they go to
   `audio/stems/` and are muxed into the MP4 (one ffmpeg amix + -shortest).
6. **Polish (optional)** — per-scene 2D cutout animation (blinking, sparks,
   flying metal) layered over keyframes, re-rendered by the same script.

## Behaviour that must stay fixed
- Scene timings and the verbatim dialogue; the blackout at 0:43 with the
  whispered «...я уволюсь» as the final beat.

## Rollback
Every render is regenerable from inputs: assets + manifest + one script
(`build_animatic.sh`). To roll back a bad build, delete `frames/*.mp4` and
`output/pilot_animatic.mp4` and re-run the script; assets and manifest are never
modified by the build.

## Deprecations / known gaps
- No sound track yet (phase 5); no TTS voices available in this workspace.
- No true 2D animation yet — animatic uses camera moves only (phase 6).
