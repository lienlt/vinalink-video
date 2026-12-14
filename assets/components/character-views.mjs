import {createBeginner} from './beginner.mjs';
import {createSystem} from './system.mjs';
import {createFutureSelf} from './future-self.mjs';
import {createSkeptic} from './skeptic.mjs';
import {createManager} from './manager.mjs';
import {createStrategist} from './strategist.mjs';
import {createShortcutSeeker} from './shortcut-seeker.mjs';
import {createAICharacter} from './ai-character.mjs';
export const CHARACTER_FACTORIES=Object.freeze({'CHAR-01-STRATEGIST':createStrategist,'CHAR-02-SHORTCUT-SEEKER':createShortcutSeeker,'CHAR-03-AI-UNIT':createAICharacter,'CHAR-04-THE-SKEPTIC':createSkeptic,'CHAR-05-THE-MANAGER':createManager,'CHAR-06-THE-BEGINNER':createBeginner,'CHAR-07-THE-SYSTEM':createSystem,'CHAR-08-FUTURE-SELF':createFutureSelf});
export const TURNAROUND=Object.freeze({front:0,'three-quarter':45,side:90,back:180});
export function createCharacter(THREE,id){const fn=CHARACTER_FACTORIES[id];if(!fn)throw Error('Unknown character '+id);return fn(THREE);}
// Same mesh, four inspection views. No duplicate per-angle art or geometry.
export function inspectionCamera(view){if(!(view in TURNAROUND))throw Error('Unknown view '+view);return {az:TURNAROUND[view],el:0,roll:0,sway:0,blur:0,fov:8};}
