# Vinalink Native Video Factory
Motion Educator is the primary engine. Claude Animated Shorts and MG Styles 15 are independent secondary engines. All pinned by full commit SHA. Old self-written cinematic code and banks preserved under legacy/cinematic, not the production path.

## Clone and initialize
```sh
git clone https://github.com/lienlt/vinalink-video.git
cd vinalink-video
python3 bootstrap.py
```
This fetches native code only. To fetch the primary alone use --primary-only. Inspect native setup scripts and licenses before executing. No automatic paid calls.
```sh
cd engines/motion-educator
npm install
npm install -D playwright
npx playwright install chromium
node kit/tools/doctor.mjs
npm test
```
Follow native README for Python/numpy, FFmpeg, graphics and audio prerequisites. Review audio library rights before bash kit/audio/fetch.sh. Then follow SKILL.md. Open Claude Code at repository root and ask for a Vietnamese Vinalink film. Use native storyboard, reference checks and render tools. For a new workspace:
```sh
node engines/motion-educator/kit/tools/new.mjs workspace ai-context --template glass --portrait
```
From workspace install dependencies following upstream instructions, author storyboard and film, then run native storyboard/render/lookmatch/make/check commands as documented. Do not confuse scaffold with finished video.
## Status
Pinned source integration only; upstream clone, dependency install, native sample render, Vietnamese adaptation, visual approval and commercial dependency review have not been run. See docs/QUALITY.md. Legacy archives are not approved production assets.
