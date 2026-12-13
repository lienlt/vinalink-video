# Vinalink Native Video Factory — Context v2.0
Primary engine Motion Educator; secondary engines remain separately pinned. Native source and renderer preserved. Read AGENTS.md and context/CONTEXT_AUTHORITY.md.
## Setup
```sh
git clone https://github.com/lienlt/vinalink-video.git
cd vinalink-video
python3 bootstrap.py --primary-only
```
Inspect source setup, dependency and asset licenses. Follow native README and SKILL.md for Node, Python, FFmpeg, Playwright and workspace dependencies. No automatic paid calls.
## Benchmark first
Read benchmarks/README.md. Current style PENDING_BENCHMARK, preferred candidate micro. No production style approved. Run:
```sh
python3 scripts/style_gate.py
```
Expected initial result HOLD. Benchmark original source and Vietnamese pilot, obtain human approval, update registry and lock. Gate checks metadata only, not video quality.
## Episode production after approval
Supply script.txt and voice.wav, plus sources.json when needed. Open Claude Code in repo root, ask it to follow AGENTS.md and native workflow. It must select the locked default template, generate storyboard from narration, review rendered stills, render and verify. Technical brief directions are advisory. No legacy renderer.
## Status
Context policy implemented; native setup, render, style approval and end-to-end production remain NOT_RUN.
