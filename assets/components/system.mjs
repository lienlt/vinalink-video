import {C,factory} from './identity.mjs';
// CHAR-07: articulated filing cabinet, not a humanoid reskin.
export function createSystem(THREE){
 const {group,box,ell,ring,rod,tube}=factory(THREE),root=group(null),hips=group(root,0,.72,0),torso=group(hips,0,.50,0),head=group(torso,0,.57,.36),arms=[],legs=[],faces={};
 root.name='CHAR-07-THE-SYSTEM';const steel=0x64748b,dark=0x344359,metal=0xaeb9c9;
 box(torso,0,.05,0,1.04,1.30,.70,dark);box(torso,0,.06,.36,.98,1.22,.06,steel);
 for(let i=0;i<3;i++){const y=-.42+i*.22;box(torso,0,y,.42,.77,.19,.08,metal);box(torso,0,y,.47,.23,.055,.035,dark);}
 for(const s of [-1,1]){
  const sh=group(torso,s*.57,.39,0);ell(sh,0,-.07,0,.13,.15,.13,dark);ell(sh,0,-.23,0,.12,.20,.12,steel);const elbow=group(sh,0,-.40,0);ell(elbow,0,-.15,0,.115,.20,.12,dark);ell(elbow,0,-.34,0,.14,.14,.13,dark);arms.push({shoulder:sh,elbow});
  const leg=group(hips,s*.28,-.12,0);ell(leg,0,-.17,0,.13,.23,.13,dark);const knee=group(leg,0,-.32,0);box(knee,0,-.12,.07,.34,.24,.45,dark);ell(knee,0,-.15,.17,.19,.11,.22,steel);legs.push({leg,knee});
  for(let i=0;i<3;i++){let m=box(torso,s*(.34+i*.10),.62+i*.045,-.14,.085,.39,.44,i%2?C.strategy:C.navy);m.rotation.z=s*.09;box(torso,s*(.34+i*.10),.63+i*.045,.09,.05,.10,.015,C.white);}
 }
 const gear=group(torso,0,.87,-.04);ring(gear,0,0,0,.23,.078,metal);
 for(let i=0;i<10;i++){const a=i*Math.PI/5;const m=box(gear,Math.sin(a)*.29,Math.cos(a)*.29,0,.11,.14,.13,metal);m.rotation.z=-a;}
 // Interlocking links, alternately perpendicular.
 for(let i=0;i<10;i++){let t=i/9;const link=ring(torso,-.53+1.06*t,.39-.57*t,.46,.081,.023,metal);link.scale.x=1.35;link.rotation.z=-.5;link.rotation.y=i%2?1.15:0;}
 const lock=group(torso,.33,-.13,.55);const loop=ring(lock,0,.11,0,.085,.023,metal);box(lock,0,0,0,.20,.21,.12,0xd9a326);ell(lock,0,0,.067,.023,.035,.012,C.ink);
 const warn=group(torso,.40,.25,.48);const shape=new THREE.Shape();shape.moveTo(0,.15);shape.lineTo(-.14,-.11);shape.lineTo(.14,-.11);shape.closePath();const wm=new THREE.Mesh(new THREE.ExtrudeGeometry(shape,{depth:.025,bevelEnabled:false}),new THREE.MeshStandardMaterial({color:C.red}));warn.add(wm);box(warn,0,.025,.03,.026,.12,.02,C.white);ell(warn,0,-.06,.04,.017,.017,.01,C.white);
 for(const name of ['neutral','question','focus','aha','breakdown']){
  const g=group(head,0,-.24,.08);faces[name]=g;
  for(const s of [-1,1]){const x=s*.23;
   if(name==='breakdown'){rod(g,[x-.07,-.05,0],[x+.07,.08,0],.024,C.ink);rod(g,[x-.07,.08,0],[x+.07,-.05,0],.024,C.ink);}
   else{ell(g,x,.04,0,.12,name==='question'?.105:.072,.025,C.white);ell(g,x,.04,.027,.047,.051,.014,C.ink);const b=box(g,x,.13,.03,.26,.045,.04,C.ink);b.rotation.z=s*(name==='focus'?.25:name==='question'?-.22:0);}
  }
  if(name==='aha')ell(g,0,-.10,.015,.065,.055,.022,C.ink);else tube(g,[[-.10,-.13,.01],[0,-.085,.025],[.10,-.13,.01]],.021,C.ink);
 }
 function expression(name='neutral'){name=({overloaded:'question',error:'aha',annoyed:'focus',blocked:'focus',collapsed:'breakdown'})[name]??name;if(!Object.hasOwn(faces,name))name='neutral';for(const [k,g] of Object.entries(faces))g.visible=k===name;}
 function pose(name='neutral',amount=1){
  const a=Number.isFinite(amount)?Math.max(0,Math.min(1,amount)):0;
  for(const {shoulder,elbow} of arms){shoulder.rotation.set(0,0,0);elbow.rotation.set(0,0,0);}
  for(const {leg,knee} of legs){leg.rotation.set(0,0,0);knee.rotation.set(0,0,0);}
  torso.rotation.set(0,0,0);head.rotation.set(0,0,0);gear.rotation.z=0;
  if(name==='point'||name==='block'){arms[1].shoulder.rotation.z=1.35*a;arms[1].elbow.rotation.x=-.65*a;}
  if(name==='present'||name==='question'||name==='overload'){for(let i=0;i<2;i++){arms[i].shoulder.rotation.z=(i?1:-1)*.60*a;arms[i].elbow.rotation.x=-1.1*a;}torso.rotation.z=.10*a;gear.rotation.z=.5*a;}
  if(name==='breakdown'){torso.rotation.x=.28*a;torso.rotation.z=-.20*a;for(const {leg,knee} of legs){leg.rotation.x=-.40*a;knee.rotation.x=.65*a;}}
 }
 pose();expression();return {root,head,torso,hips,arms,legs,pose,expression,gear,lock};
}
