# Original Vinalink 3D component prototype
These are actual procedural Three.js meshes, not image cutouts. They are first-pass stylized approximations of the 2D reference, not a finished sculpt, skinned rig, or exact image-to-3D reconstruction. No upstream character or palette copied. Y-up, +Z forward. All functions accept native space.THREE; no separate renderer or dependency version. Copy this directory into a native film's assets/components before use. Import index.mjs from film.js; add returned root/groups to native space.scene. Use native stage3d.js with rig:true and fixed near-orthographic Isometric angle; no copied source shot sequence. For example:
```js
import {createStrategist,createProps,createWorld} from './assets/components/index.mjs';
const person=createStrategist(space.THREE);
space.scene.add(person.root);
person.pose('present');
const props=createProps(space.THREE);
const unit=props.aiUnit();unit.position.set(2,0,0);space.scene.add(unit);
Object.assign(space.cam,{az:45,el:35.26,fov:8,dist:55,tx:0,ty:1,tz:0,roll:0,sway:0,blur:0});
// Call native space.render from film.each, as described in upstream SKILL.
```
Character groups expose head, torso, hips, arms and legs; pose() resets arm transforms, expression() is a limited study (not facial rig). Motion can be tweened by native timeline. Strategy card is abstract, not literal text. World layer is optional. All geometry and material code authored for Vinalink; native Three.js version pinned by upstream. Actual native render, likeness review, branded golden frames and user approval REQUIRED before production. 
