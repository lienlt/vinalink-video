# Eight-character cast — prototype
All eight are original procedural Three.js assets using native space.THREE. Same mesh is used at all four angles, not separate front/side sprites. No skinned rig or exact sculpt. CHAR-02 has hero, four-view turnaround and four-expression reference sheets in assets/visual-identity; the dedicated action pose sheet is now imported. Existing mesh has not been revised or reviewed against the new sheets. CHAR-03 generated sheet is a reference, not a mesh. No logo copied from generated sheet; logo requires authorized vector asset.
```js
import {createCharacter,inspectionCamera} from './assets/components/index.mjs';
const a=createCharacter(space.THREE,'CHAR-01-STRATEGIST');
const b=createCharacter(space.THREE,'CHAR-02-SHORTCUT-SEEKER');
const c=createCharacter(space.THREE,'CHAR-03-AI-UNIT');
a.root.position.x=-2;b.root.position.x=2;
space.scene.add(a.root,b.root,c.root);
b.pose('question');b.expression('question');
c.pose('analyze');c.setState('processing');
// inspection only:
Object.assign(space.cam,inspectionCamera('side'));
```
Each factory exposes root/head/torso/hips/arms/legs, pose(name,amount), expression(name). AI also has setState(idle/processing/blocked/success) and analyze/execute/suggest poses. Pose and expression are discrete prototypes, not facial blendshapes. Use native timeline for smooth transforms. Do not force cast into every episode. 

## CHAR-04 and CHAR-05
Both use business-character.mjs and the same public rig interface as CHAR-01. Reference sheets imported and byte-verified. CHAR-04: verify, compare, challenge, think; CHAR-05: direct, review, decide, pressure. Both accept neutral/point/present/question and neutral/question/focus/aha. Native renders and visual approval pending. No prop animation, locomotion or skinned rig claimed.

## CHAR-06 through CHAR-08
CHAR-06 Beginner: ask/discover/practice, curious/confused/excited. CHAR-07 System: overload/block/breakdown, overloaded/error/annoyed/collapsed. CHAR-08 Future Self: goal/sprint/celebrate, confident/determined/satisfied. Same factory API and Y-up/+Z-forward geometry. Beginner and Future Self share learner-character.mjs; System has its own filing cabinet geometry, gear and lock. Sprint is a static pose, not a locomotion cycle. Cape is a single double-sided procedural surface, not cloth simulation. Reference sheets imported and byte-verified; native render and human approval pending.
