import {createStage3D} from '../../engines/motion-educator/kit/engine/stage3d.js';
import {createCharacter,createProps} from '../../assets/components/index.mjs';
const cases=await (await fetch('./cases.json')).json();
const c=cases.find(x=>x.id===new URLSearchParams(location.search).get('case'));
if(!c)throw Error('Unknown case');
const space=createStage3D(document.querySelector('#space'),{rig:true,shadows:true,distance:50,fov:8,environment:.42});
const T=space.THREE;
let root,person;
if(c.kind==='prop'){root=createProps(T)[c.factory]();}
else{person=createCharacter(T,c.character??'CHAR-01-STRATEGIST');person.pose(c.pose??'neutral');person.expression(c.expression??'neutral');root=person.root;}
space.scene.add(root);
root.updateMatrixWorld(true);
const bounds=new T.Box3().setFromObject(root);
root.position.y-=bounds.min.y;
root.updateMatrixWorld(true);
const b=new T.Box3().setFromObject(root);
const center=b.getCenter(new T.Vector3()),size=b.getSize(new T.Vector3());
let target=center.clone(),span=Math.max(size.x,size.y,size.z)*1.35;
if(c.kind==='expression'){const head=new T.Box3().setFromObject(person.head);target=head.getCenter(new T.Vector3());span=Math.max(...head.getSize(new T.Vector3()).toArray())*1.7;}
const az=c.az??(c.kind==='expression'?0:45),el=c.el??(c.kind==='expression'?0:35.26);
Object.assign(space.cam,{az,el,tx:target.x,ty:target.y,tz:target.z,dist:span/(2*Math.tan(4*Math.PI/180)),fov:8,roll:0,sway:0,blur:0});
space.floor({y:0,size:100,opacity:.25});
space.fitShadow(12);
space.render(1,0);
await new Promise(requestAnimationFrame);
window.__assetReady={id:c.id,meshCount:0};
root.traverse(o=>{if(o.isMesh)window.__assetReady.meshCount++;});
