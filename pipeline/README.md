# KHAI MỞ Content Factory v3
Input: one raw material (URL, quote, repo, dataset or observation). Channel identity in context is authoritative. Run stages in STAGES.json in order, reading upstream SKILL.md and its needed references at the pinned commit. Preserve upstream code; do not run arbitrary installers, network uploads or paid API calls. If research runtime unavailable, use authorized research tools or record HOLD. Sources with HOLD_LICENSE must not be initialized or used; documented fallback is active.

## Start / resume
```sh
git submodule update --init directors/scene-director/upstream upstream/research upstream/marketing upstream/education upstream/youtube-agent upstream/content-creator upstream/creative-director upstream/lateral-thinking upstream/storytelling upstream/video-director upstream/shotcraft
python3 bootstrap.py --primary-only
```
Verify every pin and inspect dependencies before use. This is agent orchestration, not an unattended executable renderer. Create an episode workspace with records named for each stage output; each records source IDs, prior artifact IDs, status, assumptions, evidence and unresolved risks. Never invent facts or mark PASS without evidence. Use contracts/RECORD_CONTRACT.md. Channel context governs conflicts. No auto-publishing.

Run 01–06 from supplied material. Stop at AWAITING_HUMAN_HOOK and show the options. After an explicit human selection, research evidence at 07. On PASS write and edit at 08–09, deliver clean script and stop AWAITING_USER_VOICE. On user voice.wav, resume stage 10, align and compare actual narration; no TTS. Then direction and native production with existing storyboard/still/style gates. If voice differs, hold for approval of transcript or replacement take. Long episodes require benchmark; do not claim long-form support. Final MP4 only when native production and human approval permit; otherwise benchmark only. Learning requires supplied real analytics.

V2: read PRODUCTION_V2.md; asset-factory tools are initialized separately only after hardware/rights review. See benchmarks/v2/PLAN.md. No automated install, paid calls or change to voice checkpoint.

V3: initialize upstream/videoforge and upstream/video-production separately when needed. OpenMontage fork is isolated reference only; inspect AGPL and provenance before initializing/executing. Read PRODUCTION_V3.md and benchmarks/v3/PLAN.md. No new runtime integration asserted.

V3.1 local executable adapters: see [RUNTIME.md](RUNTIME.md). Checkpoint/board and native cache/QA code added; tests not run. No automatic agent execution or production approval.
