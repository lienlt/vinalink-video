# V3.1 executable local adapters (benchmark only)
These are original Vinalink adapters based on the documented concepts, not an import of OpenMontage/Backlot or VideoForge. Single writer; local read-only production board. No automatic AI stage execution. Python 3.10+, ffmpeg/ffprobe for QA, native Node/Playwright setup for rendering.
```sh
python3 scripts/factory_runtime.py pilot init material.txt
python3 scripts/factory_runtime.py pilot status
python3 scripts/factory_runtime.py pilot board --port 8766
# In another terminal: after each actual stage:
python3 scripts/factory_runtime.py pilot record 01 material-map.json
# After recording 02–06, show the options and wait for the human.
python3 scripts/factory_runtime.py pilot status
# Substitute the actual human choice and reviewer. Never auto-run this command.
python3 scripts/factory_runtime.py pilot select-hook "$HOOK_ID" --reviewer "$REVIEWER"
# Now research the selected promise. Record 07 before drafting 08.
python3 scripts/factory_runtime.py pilot record 07 evidence.json
# After stage 09 and actual user recording:
python3 scripts/factory_runtime.py pilot voice voice.wav
python3 scripts/factory_runtime.py pilot record 10 voice-alignment.json --file voice.wav
python3 scripts/native_media.py render workspace/FILM/films/pilot --benchmark
python3 scripts/native_media.py qa final.mp4 --expected 30 --report workspace/pilot-qa.json
```
Records follow contracts/RECORD_CONTRACT.md and must contain actual QA evidence. Attach relevant files with repeated --file. Stages 09–13 require attachments; stage 10 requires the exact user WAV. Board localhost only (refresh every 5 seconds); no upload or publishing. Invalidated records are retained in history. Revision limit 3 per stage; human can create a new episode after review. A killed writer may leave .writer.lock: remove only after verifying no writer is running. State integrity is not authentication; human review required.
Native cache wraps existing 4-second segment system. Exact unchanged dependency fingerprint + verified output hashes yields cache hit. On changed dependency force full render; interrupted same-key renders resume using native stamps. No automatic --only because native renderer restamps unaffected segments; true selective shot invalidation needs a dependency map and proof. Keep all local assets inside native workspace; no remote assets. QA measures codec/format/fps/duration, black/frozen candidates and loudness; thresholds provisional, human review of candidates and semantic/visual QA remains mandatory. Exit 0 technical checks clear, 1 failed, 2 visual candidate review. No release approval. Benchmark wrapper intentionally refuses production render; follow existing native approved workflow.

## Original Isometric benchmark

Vinalink defaults to **portrait 9:16 (1080×1920)**. Use `--template isometric --portrait` for new films.
The pinned engine supplies only one Isometric example, `examples/internet-dns` (1920×1080).
The adapter accepts that exact path in the engine checkout only with `--benchmark`.
It checks the picture against the native dimensions and storyboard duration. The QA CLI still requires portrait.
Keep this sample isolated and labelled NOT FOR RELEASE. See [run evidence](../benchmarks/v3/native-run/README.md).

## Human hook checkpoint

Use [the record contract](../contracts/RECORD_CONTRACT.md) for stages 01–09. After 06, status and the read-only board return the value and hook options. Show these verbatim. Wait for an explicit human reply before recording the selected ID with `select-hook`. The CLI records a decision, reviewer, timestamp and package hash. It cannot authenticate the reviewer or evaluate source credibility. Do not infer consent from silence or a score.

To change a selection, invalidate 06 with a reason, record the revised options, then obtain a fresh selection. Invalidate 05 instead if the promised value changes. Existing episodes with earlier context hashes stay on HOLD. Start a new episode or explicitly migrate after review.
