# Render MP4 from a supplied script and voice

From the repository root, use a new episode ID and local input paths.

```sh
python3 bootstrap.py --primary-only
python3 scripts/factory_runtime.py pilot init script.txt voice.wav
python3 scripts/factory_runtime.py pilot status
python3 scripts/factory_runtime.py pilot board --port 8766
```

If the recording arrives later, initialize with script.txt alone and use `python3 scripts/factory_runtime.py pilot voice voice.wav`. Replacing the take invalidates downstream records. Keep both source files in place. A changed script requires a new episode ID. Old episodes remain read-only.

The CLI tracks work. A director or agent implements the visual scenes using the native skill. Follow [the four stages](STAGES.json) and [record contract](../contracts/RECORD_CONTRACT.md). Attach the actual artifacts at each step.

```sh
python3 scripts/factory_runtime.py pilot record 10 alignment.json --file voice.wav
python3 scripts/factory_runtime.py pilot record 11 direction.json --file "$FILM/storyboard.json"
python3 scripts/style_gate.py --storyboard "$FILM/storyboard.json"
```

When the gate reports HOLD, use isolated benchmarks only. After visual approval and a passing production gate, run these commands from a prepared Motion Educator workspace with the matched take, actual timing, implemented shots and cue sheet.

```sh
node kit/tools/render.mjs films/pilot --fps 60
python3 kit/audio/mix.py films/pilot
node kit/tools/check.mjs films/pilot
```

Back at the repository root, inspect the mixed film including audio. Use the duration of the aligned native storyboard.

```sh
python3 scripts/native_media.py qa "$FILM/out/pilot.mp4" --expected "$SECONDS_PLANNED" --report workspace/qa.json
python3 scripts/factory_runtime.py pilot record 12 production.json --file "$FILM/out/pilot.mp4"
python3 scripts/factory_runtime.py pilot record 13 review.json --file workspace/qa.json
```

Native cache wraps existing 4-second segment system. Exact unchanged dependency fingerprint + verified output hashes yields cache hit. On changed dependency force full render; interrupted same-key renders resume using native stamps. No automatic --only because native renderer restamps unaffected segments; true selective shot invalidation needs a dependency map and proof. Keep all local assets inside native workspace; no remote assets. QA measures codec/format/fps/duration, black/frozen candidates and loudness; thresholds provisional, human review of candidates and semantic/visual QA remains mandatory. Exit 0 technical checks clear, 1 failed, 2 visual candidate review. No release approval. Benchmark wrapper intentionally refuses production render; follow existing native approved workflow.

## Original Isometric benchmark

Vinalink defaults to **portrait 9:16 (1080×1920)**. Use `--template isometric --portrait` for new films.
The pinned engine supplies only one Isometric example, `examples/internet-dns` (1920×1080).
The adapter accepts that exact path in the engine checkout only with `--benchmark`.
It checks the picture against the native dimensions and storyboard duration. The QA CLI still requires portrait.
Keep this sample isolated and labelled NOT FOR RELEASE. See [run evidence](../benchmarks/v3/native-run/README.md).
