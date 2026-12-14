# Release gates
1. Fetch pinned engine; check license and dependency rights. 2. Run native doctor/test. 3. Render original example stills and full example without modifications; save exact commands, logs, frames and output metadata. 4. Compare against native golden stills using lookmatch where supported and independent human review. 5. Adapt Vinalink brand in a workspace, not upstream, and approve new golden frames. 6. Produce 30s Vietnamese pilot; confirm mobile readability, meaningful action, scene variation, evidence accuracy, voice pronunciation and alignment, absence of accidental black/frozen frames, audio levels. 7. Repeat a second episode. All gates currently NOT_RUN. A source template marked ready does not mean locally validated. No release if missing evidence. Avoid forcing a fixed cut interval when understanding requires a hold.

V2 additions: benchmarks/v2/PLAN.md; isolated 3D asset, creative, art, motion, long-form and sound checks. All NOT_RUN. Apply frame/action/continuity critique and independent review to actual native outputs. Existing approval requirements unchanged.

V3: see benchmarks/v3/PLAN.md for checkpoint/resume, native QA fixtures, cache invalidation, source audit and comparative pilot. NOT_RUN. No release gate waived.

V3.1 technical QA command: python3 scripts/native_media.py qa VIDEO --report REPORT. Technical checks only; do not treat clear results as release approval. Benchmark tests NOT_RUN.
