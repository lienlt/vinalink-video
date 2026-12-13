import {C,factory} from './identity.mjs';
// CHAR-03, independent of the existing static AI processing prop. No source mascot copied.
export function createAICharacter(THREE){
 const {group,box,ell,tube,ring,rod}=factory(THREE),root=group(null);root.name='CHAR-03-AI-UNIT';
 const torso=group(root,0,.65,0),head=group(torso,0,.53,0),arms=[],legs=[],faces={};
 // Rounded shell from a bevelled extruded shape, not a flat image.
 function rounded(p,x,y,z,w,h,d,r,color){const s=new THREE.Shape(),a=-w/2,b=-h/2;s.moveTo(a+r,b);s.lineTo(a+w-r,b);s.quadraticCurveTo(a+w,b,a+w,b+r);s.lineTo(a+w,b+h-r);s.quadraticCurveTo(a+w,b+h,a+w-r,b+h);s.lineTo(a+r,b+h);s.quadraticCurveTo(a,b+h,a,b+h-r);s.lineTo(a,b+r);s.quadraticCurveTo(a,b,a+r,b);
 const bevel=Math.min(.045,d/5,r/2);const geo=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:true,bevelThickness:bevel,bevelSize:bevel,bevelSegments:3,steps:1,curveSegments:12});geo.translate(0,0,-d/2);
 const m=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({color,roughness:.62}));m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;p.add(m);return m;}
 rounded(torso,0,0,0,.80,.50,.60,.12,C.white);
 rounded(head,0,.16,0,1.16,.90,.78,.17,C.white);
 rounded(head,0,.18,.405,.91,.61,.05,.12,C.navy);
 rounded(head,0,.65,0,.54,.09,.40,.06,C.blue);
 rounded(head,0,.705,0,.39,.035,.27,.05,C.execution);
 for(const s of [-1,1]){
  const e=ring(head,s*.62,.16,0,.20,.055,C.blue);e.rotation.y=Math.PI/2;
  const e2=ring(head,s*.67,.16,0,.115,.025,C.execution);e2.rotation.y=Math.PI/2;
  ell(head,s*.62,.16,0,.055,.14,.14,C.navy);
  const shoulder=group(torso,s*.48,.12,0);ell(shoulder,0,-.05,0,.11,.12,.11,C.blue);ell(shoulder,0,-.18,0,.12,.16,.13,C.white);
  const elbow=group(shoulder,0,-.28,0);ell(elbow,0,-.04,0,.09,.08,.09,C.blue);ell(elbow,0,-.13,0,.10,.11,.12,C.white);arms.push({shoulder,elbow});
  const leg=group(root,s*.23,.39,0);ell(leg,0,-.08,0,.12,.13,.12,C.blue);const knee=group(leg,0,-.18,0);rounded(knee,0,-.10,.04,.30,.20,.43,.07,C.white);box(knee,0,-.21,.04,.29,.055,.41,C.blue);legs.push({leg,knee});
 }
 for(let i=0;i<2;i++)box(head,0,.10+i*.10,-.42,.45,.035,.03,C.navy);
 const led=ell(torso,0,.02,.34,.065,.065,.025,C.red);
 const faceColor=0x69e0ff;
 for(const name of ['neutral','question','focus','aha']){const g=group(head,0,.18,.45);faces[name]=g;
 for(const s of [-1,1]){const x=s*.24;if(name==='focus'){rod(g,[x-.08,.11,0],[x+.08,.04,0],.027,faceColor);}else if(name==='question'){ell(g,x,.06,0,.045,.065,.02,faceColor);}else{tube(g,[[x-.08,.02,0],[x,.10,0],[x+.08,.02,0]],.024,faceColor);} }
 if(name==='aha')ell(g,0,-.12,0,.075,.048,.02,faceColor);else tube(g,[[-.07,-.09,0],[0,-.12,0],[.07,-.09,0]],.019,faceColor);
 }
 function expression(name='neutral'){if(!(name in faces))name='neutral';for(const [k,g] of Object.entries(faces))g.visible=k===name;}
 function pose(name='neutral',amount=1){const a=Math.max(0,Math.min(1,amount));for(const o of arms){o.shoulder.rotation.set(0,0,0);o.elbow.rotation.set(0,0,0);}head.rotation.set(0,0,0);if(name==='point'||name==='suggest'){arms[1].shoulder.rotation.z=1.45*a;arms[1].elbow.rotation.x=-.7*a;}if(name==='present'||name==='execute'||name==='analyze'){for(let i=0;i<2;i++){arms[i].shoulder.rotation.z=(i?1:-1)*.30*a;arms[i].elbow.rotation.x=-1.2*a;}head.rotation.x=name==='analyze'?.10*a:0;}if(name==='question')head.rotation.z=.16*a;}
 function setState(name='idle'){const state={idle:'neutral',processing:'focus',blocked:'question',success:'aha'}[name]??'neutral';expression(state);led.material=led.material.clone();led.material.color.setHex(name==='blocked'?C.red:name==='success'?C.asset:C.execution);}
 pose();expression();return {root,head,torso,hips:root,arms,legs,pose,expression,setState};
}
