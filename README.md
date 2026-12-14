# Vinalink Native Video Factory — Context v2.2
Primary engine Motion Educator; secondary engines remain separately pinned. Native source and renderer preserved. Read AGENTS.md and context/CONTEXT_AUTHORITY.md.
## Setup
```sh
git clone https://github.com/lienlt/vinalink-video.git
cd vinalink-video
python3 bootstrap.py --primary-only
```
Inspect source setup, dependency and asset licenses. Follow native README and SKILL.md for Node, Python, FFmpeg, Playwright and workspace dependencies. No automatic paid calls.
## Benchmark first
Read benchmarks/README.md. The user approved VINALINK STRATEGIC ISOMETRIC 3D as the sole channel direction. Production remains on hold pending the Vinalink pilot and evidence review. Run:
```sh
python3 scripts/style_gate.py
```
Expected initial result HOLD. Benchmark original source and Vietnamese pilot, obtain human approval, update registry and lock. Gate checks metadata only, not video quality. Before release also run python3 scripts/style_gate.py --storyboard PATH to verify the actual storyboard template.
## Episode production after approval
Supply script.txt and voice.wav, plus sources.json when needed. Open Claude Code in repo root, ask it to follow AGENTS.md and native workflow. It must use native Isometric exclusively (--template isometric --portrait), generate storyboard from narration, review rendered stills, render and verify. Technical brief directions are advisory. No legacy renderer.
## Status
Context policy implemented; native setup, render, style approval and end-to-end production remain NOT_RUN.

## Original identity
Read context/VISUAL_IDENTITY.md and JSON; references listed in assets/visual-identity/manifest.json. All 20 available reference images are committed; see the manifest and visual-identity README. Procedural 3D prototype meshes exist but are not render-validated or production rigs. Native Isometric is the sole template; brand-specific characters, colors, signatures and camera intent are original.

## Scene Director
Initialize the pinned MIT DirectorSKILL submodule:
```sh
git submodule update --init directors/scene-director/upstream
```
Read directors/scene-director/README.md and HANDOFF.md before native storyboard. Direction only; native renderer unchanged. Integration benchmark NOT_RUN.

## KHAI MỞ Content Factory
Material-only intake: follow pipeline/README.md. Five additional licensed source submodules pinned; two README-only license candidates held pending review. User provides voice after script; no TTS. Agent-driven workflow, not yet benchmarked end to end.
