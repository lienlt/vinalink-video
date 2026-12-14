# V3 acceptance — NOT_RUN
1. Check all source pins, licenses (including fork provenance), dependencies and local hardware.
2. Checkpoint: interrupt at stage 09, resume on actual voice, reject stale input hash and invalid artifact, cap revision loops. Compare against OpenMontage isolated reference only.
3. QA: build native fixture clips with known black/frozen frames, intentional holds, out-of-safe-area text, sync and identity defects; measure false positives/negatives. Validate VideoForge QA compatibility before adoption.
4. Cache: modify one shot; prove unchanged shot outputs reused and dependent hashes invalidated. Verify final audio clock and continuity.
5. Educational source audit: each factual claim traceable, caveats retained, archive source and output manifest.
6. Render same 30-second Vietnamese pilot with V2 baseline and V3 candidate using identical voice and assets; blind review actual frames and motion. Extend to second episode and 8-minute test only after pass.
Record commands, versions, hashes, outputs, measurements, reviewer and failures. No invented scores. No production release until existing style gate passes.