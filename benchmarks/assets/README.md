# 3D asset benchmark — 17 samples
Status NOT_RUN. Uses unmodified pinned native stage3d.js; not a substitute renderer. Four turnaround views are inspection-only, not episode camera grammar. 4 expressions, 3 poses, 6 props. 
From root:
```sh
python3 bootstrap.py --primary-only
cd engines/motion-educator
npm install
npm install --no-save playwright
npx playwright install chromium
cd ../..
node benchmarks/assets/run.mjs
```
For system Chromium set CHROMIUM_PATH. Output PNG and hash report in benchmarks/assets/out. Check every PNG visually (nonblank, no clipping). Extract original user-provided reference ZIP into repository root; compare files under assets/visual-identity with cases.json cell indices (row-major; turnaround and poses horizontal, expression 2x2, props 3x2 excluding character silhouette). Review manually, note geometry and likeness defects, revise source and rerun. Review.json is NOT_RUN; do not mark approved without actual evidence. A static render does not prove production animation quality. Keep engine untouched. No source palette or character reuse.
