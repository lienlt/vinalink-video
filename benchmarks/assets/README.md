# 3D asset benchmark — 94 samples
Status NOT_RUN. Uses unmodified pinned native stage3d.js; not a substitute renderer. Four turnaround views are inspection-only, not episode camera grammar. 4 expressions and 3 poses per character, plus 6 props. Eight characters: 88 character samples + 6 prop samples = 94. 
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
For system Chromium set CHROMIUM_PATH. Output PNG and hash report in benchmarks/assets/out. Check every PNG visually (nonblank, no clipping). Reference files are committed in the repository; compare files under assets/visual-identity with cases.json cell indices (row-major; turnaround and poses horizontal, expression 2x2, props 3x2 excluding character silhouette). Review manually, note geometry and likeness defects, revise source and rerun. Review.json is NOT_RUN; do not mark approved without actual evidence. A static render does not prove production animation quality. Keep engine untouched. No source palette or character reuse.

CHAR-02 hero, four-view turnaround and four-expression sheet are committed. Use the row-major cell indices in cases.json. Dedicated CHAR-02 action-pose sheet is not yet available; use hero as general reference only. CHAR-03 sheet is committed; compare its panels manually. All references are design images, not native renders. Review separately. Do not reuse old review approvals after code changes.

CHAR-04 and CHAR-05 reference uploads pending; compare manually after upload. All new cases NOT_RUN.

CHAR-06/07/08 reference uploads pending; 33 added cases NOT_RUN.
