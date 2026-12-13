import * as T from 'three';
import {validate,sample} from './core.mjs';
import {compileEpisode} from './bank-runtime.mjs';
const names=['characters','worlds','performance','actions','lighting','camera','materials','props'];
const b=Object.fromEntries(await Promise.all(names.map(async n=>[n,await (await fetch('/banks/'+n+'.json')).json()])));
const e=validate(compileEpisode(await (await fetch('/episode.json')).json(),b));
const lightBank=Object.fromEntries(b.lighting.items.map(x=>[x.id,x]));
const matBank=Object.fromEntries(b.materials.items.map(x=>[x.id,x]));
const propBank=Object.fromEntries(b.props.items.map(x=>[x.id,x]));
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setSize(e.width,e.height);renderer.setPixelRatio(1);renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.outputColorSpace=T.SRGBColorSpace;document.body.appendChild(renderer.domElement);
const scene=new T.Scene();scene.background=new T.Color('#e7edf5');scene.fog=new T.Fog('#e7edf5',12,32);
const camera=new T.PerspectiveCamera(38,e.width/e.height,.1,70);
const hemi=new T.HemisphereLight('#ffffff','#657b96',2.1);scene.add(hemi);
const sun=new T.DirectionalLight('#fff2d6',2.8);sun.position.set(-5,8,5);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-9,right:9,top:9,bottom:-9});scene.add(sun);
const navy='#142744',blue='#1e409a',red='#da1f28',green='#10b981';
const gradient=new T.DataTexture(new Uint8Array([100,180,255]),3,1,T.RedFormat);gradient.minFilter=gradient.magFilter=T.NearestFilter;gradient.needsUpdate=true;
function box(w,h,d,x,y,z,color,parent=scene,ink=true){const geo=new T.BoxGeometry(w,h,d);const m=new T.Mesh(geo,new T.MeshToonMaterial({color,gradientMap:gradient}));m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;parent.add(m);if(ink){const edge=new T.LineSegments(new T.EdgesGeometry(geo),new T.LineBasicMaterial({color:navy,transparent:true,opacity:matBank.ink.opacity}));m.add(edge);}return m;}
box(20,.16,20,0,-.08,0,matBank.floor.color,scene,false);
for(let i=-8;i<=8;i++){box(.025,.012,18,i,0.008,0,'#b3c4d6',scene,false);box(18,.012,.025,0,.008,i,'#b3c4d6',scene,false);}
box(13,4,.2,0,2,-4,matBank.wall.color);
for(let i=-5;i<=5;i+=2){box(.12,3.7,.15,i,1.85,-3.8,'#b8c9df');box(1.5,1.6,.12,i+.8,2.6,-3.78,'#aacbe7');}
for(let i=0;i<3;i++){box(.85,2.1,.7,-3.6+i*.9,1.05,-2.3,blue);for(let j=0;j<4;j++)box(.65,.08,.05,-3.6+i*.9,.5+j*.4,-1.93,'#eaf0f8');}
const machine=new T.Group();scene.add(machine);machine.position.fromArray(propBank.CONTEXT_MACHINE.position);
box(1.75,.35,1.1,0,.175,0,navy,machine);box(1.6,2.05,.85,0,1.38,0,blue,machine);box(1.28,.85,.06,0,1.9,.455,'#edf4fd',machine);
const slot=box(.8,.48,.08,0,1.05,.46,red,machine);
const status=box(.9,.12,.08,0,2.08,.5,red,machine);
const module=box(.58,.31,.22,0,1,.7,'#f59e0b');
const papers=[];for(let i=0;i<propBank.PAPER_OUTPUT.count;i++)papers.push(box(.48,.055,.34,1.6,.45,-.2,'#ffffff'));
box(2,.25,.85,2,.4,-.2,navy);box(.17,.4,.17,1.4,.2,-.2,navy);box(.17,.4,.17,2.6,.2,-.2,navy);
const canvas=document.createElement('canvas');canvas.width=512;canvas.height=768;const ctx=canvas.getContext('2d');const tex=new T.CanvasTexture(canvas);tex.colorSpace=T.SRGBColorSpace;
const actor=new T.Sprite(new T.SpriteMaterial({map:tex,transparent:true,depthTest:true}));actor.scale.set(1.55,2.325,1);scene.add(actor);
const shadow=new T.Mesh(new T.CircleGeometry(.45,32),new T.MeshBasicMaterial({color:navy,transparent:true,opacity:.16,depthWrite:false}));shadow.rotation.x=-Math.PI/2;scene.add(shadow);
function line(points,width=13,color=navy){ctx.strokeStyle=color;ctx.lineWidth=width;ctx.lineCap='round';ctx.lineJoin='round';ctx.beginPath();points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.stroke();}
function ellipse(x,y,rx,ry,fill,stroke=navy,w=7){ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,2*Math.PI);ctx.fillStyle=fill;ctx.fill();if(w){ctx.strokeStyle=stroke;ctx.lineWidth=w;ctx.stroke();}}
function draw(s){ctx.clearRect(0,0,512,768);ctx.save();if(s.facing<0){ctx.translate(512,0);ctx.scale(-1,1);}const stride=s.walk?Math.sin(s.phase)*55:0;line([[226,495],[224+stride*.5,610],[214+stride,724]],25);line([[285,495],[287-stride*.5,610],[300-stride,724]],25);
ctx.fillStyle=e.actor.color;ctx.strokeStyle=navy;ctx.lineWidth=8;ctx.beginPath();ctx.roundRect(178,300,156,214,30);ctx.fill();ctx.stroke();line([[226,310],[256,365],[288,310]],9,'#fff');line([[181,329],[143,405],[127,467]],22);line([[332,329],[366,405-s.hand*72],[387,461-s.hand*145]],22);ellipse(127,467,15,15,'#f3d2b8');ellipse(387,461-s.hand*145,15,15,'#f3d2b8');
ellipse(256,197,117,119,'#f3d2b8');ctx.fillStyle=navy;ctx.beginPath();ctx.ellipse(256,151,115,77,0,Math.PI,Math.PI*2);ctx.fill();for(const x of [210,302]){ellipse(x,196,40,33,'#fff',e.actor.glasses,10);if(s.blink)line([[x-10,197],[x+10,197]],6);else ellipse(x+7,196,7,11,navy,navy,0);}line([[250,196],[262,196]],8,e.actor.glasses);line([[194,151],[226,146]],7);line([[285,146],[319,151]],7);if(s.emotion==='happy')line([[230,252],[256,267],[282,252]],8);else if(s.emotion==='curious')ellipse(256,254,10,14,navy,navy,0);else line([[239,254],[272,254]],7);ctx.restore();tex.needsUpdate=true;}
const pos=new T.Vector3();
window.renderFrame=(f)=>{const s=sample(e,f);draw(s);actor.position.set(s.p[0],1.1625+s.bob,s.p[2]);shadow.position.set(s.p[0],.015,s.p[2]);camera.position.fromArray(s.camera.pos);camera.lookAt(...s.camera.look);sun.color.set(lightBank[s.light].color);sun.intensity=lightBank[s.light].intensity;slot.material.color.set(s.installed?green:red);status.material.color.set(s.installed?green:red);
const a=new T.Vector3(...propBank.CONTEXT_MODULE.from),b=new T.Vector3(...propBank.CONTEXT_MODULE.to);pos.copy(a).lerp(b,s.attach);module.position.copy(pos);for(let i=0;i<papers.length;i++){papers[i].visible=s.installed;papers[i].position.set(1.3+((s.sec*.65+i*.33)%1.3),.58,-.2);}renderer.render(scene,camera);return s;};
window.renderFrame(0);window.ready=true;
