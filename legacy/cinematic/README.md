# Cinematic core alpha
Original Vinalink prototype inspired by the architecture of Animation Master Engine (coding workflow), not a port of the reference film. Three.js + Canvas billboard + Playwright + FFmpeg. No upstream source or reference images copied. The pilot is 12 seconds / 360 frames; no voice provided. Character design is a placeholder, not the approved master.

## Run
Node 22, Python optional, FFmpeg, Chromium supported by Playwright. From this folder:
```sh
npm install
npx playwright install chromium
npm test
npm run preview
npm run render
# optionally supply a recorded narration, not automatically aligned
node render.mjs --voice /path/to/voice.wav
```
Preview samples start/middle/end of each shot. Review them before full rendering. Output is local in output/pilot. Do not treat successful render as aesthetic approval. Preview scale affects encoded film size, not screenshots. The film defaults to silent if no voice is supplied.
## Quality gates
- 1080p/30fps and no shot >90 frames: contract validation.
- camera changes, position continuity and deterministic frame sampling: unit tests.
- no foot sliding, hand-to-prop contact, actor occlusion, lighting, ink outlines, DOF and grading: human review or future tests. This prototype uses approximate stride and scripted prop interpolation, not IK.
- narration timing, music/SFX, -14 LUFS final measurement, freeze/black frame detection: not complete.
- source baseline render and side-by-side comparison: not run.
- no auto approval or claim of equivalence.
## Upstream benchmark
Clone the exact commit in upstream.json separately; inspect its dependencies and Remotion commercial terms before rendering. The upstream README describes Three.js inside Remotion, whereas the PDF describes direct headless rendering. This alpha uses direct browser capture to avoid requiring Remotion. Full native adapters remain separate.
