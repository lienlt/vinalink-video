import {C,factory} from './identity.mjs';
// Shared articulated learner and future-self variants based on supplied character sheets. Y up, +Z forward.
export function createLearnerCharacter(THREE,variant){
 const future=variant==='future';
 const {group,box,ell,tube,ring,rod}=factory(THREE),root=group(null);root.name=future?'CHAR-08-FUTURE-SELF':'CHAR-06-THE-BEGINNER';
 const orange=future?0xf5f7fc:0xf1e9da, hair=future?0x282632:0x59382d, pants=0x253754, brown=0x654338;
 const hips=group(root,0,1.36,0),torso=group(hips,0,.15,0),head=group(torso,0,.99,0),arms=[],legs=[],brows=[],eyes=[],mouths={};
 ell(torso,0,.34,0,.36,.49,.23,orange);
 ell(torso,0,.04,0,.32,.09,.22,C.white);
 ell(torso,0,.66,-.10,.30,.19,.25,orange);
 box(torso,0,.18,.21,.40,.20,.05,orange);
 for(const s of [-1,1]){
  rod(torso,[s*.09,.63,.24],[s*.09,.40,.27],.016,C.white);
  ell(torso,s*.09,.39,.27,.027,.037,.024,C.white);
  if(!future)box(torso,s*.27,.40,-.02,.08,.68,.19,C.navy);
 }
 if(!future){ell(torso,0,.30,-.29,.34,.45,.20,C.navy);}
 if(!future)ell(torso,-.34,.15,-.27,.075,.24,.08,C.silver);
 for(let k=0;k<2;k++){let x=.09+k*.10;rod(torso,[x,.51,.25],[x+.055,.45,.25],.012,C.red);rod(torso,[x+.055,.45,.25],[x,.39,.25],.012,C.red);}
 const cape=group(torso,0,.67,-.23);
 if(future){
  // Curved, double-sided cape surface with thickness and a gold edge; no image textures.
  const positions=[],indices=[],rows=12,cols=12;
  for(let j=0;j<=rows;j++){const t=j/rows;for(let i=0;i<=cols;i++){const u=2*i/cols-1;positions.push(u*(.30+.26*t),-1.65*t,-.12*t-.28*t*t+.07*Math.cos(u*Math.PI*2)*t);}}
  for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){const k=j*(cols+1)+i;indices.push(k,k+cols+1,k+1,k+1,k+cols+1,k+cols+2);}
  const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));geo.setIndex(indices);geo.computeVertexNormals();const m=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({color:C.navy,side:THREE.DoubleSide,roughness:.78}));m.castShadow=true;m.receiveShadow=true;cape.add(m);
  for(const side of [-1,1])tube(cape,Array.from({length:13},(_,j)=>{const t=j/12;return [side*(.30+.26*t),-1.65*t,-.12*t-.28*t*t+.07*t];}),.018,C.strategy);
  tube(torso,[[0,.06,.24],[0,.38,.26],[0,.68,.22]],.022,C.execution);
  for(const s of [-1,1])tube(torso,[[s*.23,.10,.19],[s*.16,.07,.24],[s*.08,.07,.25]],.018,C.execution);
 }
 
 box(hips,0,0,0,.58,.22,.34,pants);
 for(const s of [-1,1]){
  const leg=group(hips,s*.16,-.07,0);ell(leg,0,-.30,0,.145,.36,.14,pants);
  const knee=group(leg,0,-.60,0);ell(knee,0,-.26,0,.12,.30,.12,pants);
  ell(knee,0,-.49,0,.13,.06,.13,pants);ell(knee,0,-.55,0,.085,.08,.09,C.skin);
  ell(knee,0,-.63,.095,.145,.10,.24,C.white);ell(knee,0,-.65,.20,.13,.045,.11,future?C.navy:C.white);
  legs.push({leg,knee});
  const shoulder=group(torso,s*.35,.59,0);ell(shoulder,0,-.22,0,.14,.27,.14,orange);
  const elbow=group(shoulder,0,-.43,0);ell(elbow,0,-.15,0,.12,.18,.12,orange);ell(elbow,0,-.34,0,.085,.13,.075,C.skin);
  if(s===-1)box(elbow,0,-.27,.09,.16,.08,.04,C.ink);
  arms.push({shoulder,elbow});
 }
 ell(head,0,-.12,0,.13,.17,.11,C.skin);ell(head,0,.22,.03,.30,.34,.26,C.skin);
 ell(head,0,.39,-.055,.32,.23,.27,hair);
 if(future){for(let i=0;i<7;i++){const lock=ell(head,-.25+i*.082,.46+Math.sin(i*.7)*.09,.10,.095,.18,.19,hair);lock.rotation.z=-.55+i*.13;}}else{ell(head,0,.65,-.16,.19,.19,.18,hair);for(let i=0;i<5;i++){const lock=ell(head,-.19+i*.07,.43,.16,.095,.18,.15,i%2?0x714a38:hair);lock.rotation.z=-.85;}}
 for(const s of [-1,1]){
  ell(head,s*.30,.18,0,.075,.105,.065,C.skin);
  const eye=ell(head,s*.115,.25,.269,.075,.050,.018,C.white);eyes.push(eye);
  ell(head,s*.115,.25,.287,.034,.037,.014,brown);ell(head,s*.115,.25,.300,.015,.020,.008,C.ink);
  const brow=group(head,s*.115,.33,.275);tube(brow,[[-.065,0,0],[0,.014,.012],[.065,0,0]],.018,hair);brows.push(brow);
  const frame=[[-.09,.057],[.085,.057],[.10,.025],[.09,-.05],[.06,-.06],[-.065,-.06],[-.10,-.035],[-.10,.025],[-.09,.057]].map(([x,y])=>[s*.115+x,.25+y,.31]);
  if(future)tube(head,frame,.012,C.ink);else ring(head,s*.115,.25,.31,.10,.012,0x654338);rod(head,[s*.215,.27,.30],[s*.30,.27,.02],.012,C.ink);
 }
 rod(head,[-.025,.28,.31],[.025,.28,.31],.013,C.ink);ell(head,0,.18,.285,.045,.065,.045,C.skin);
 mouths.neutral=tube(head,[[-.075,.10,.27],[0,.086,.29],[.075,.105,.27]],.013,0x963d32);
 mouths.question=tube(head,[[-.05,.085,.27],[0,.105,.29],[.05,.095,.27]],.013,0x963d32);
 mouths.focus=tube(head,[[-.06,.09,.27],[0,.09,.29],[.06,.09,.27]],.012,0x963d32);
 mouths.aha=ell(head,0,.095,.28,.08,.045,.025,0x682b27);
 function pose(name='neutral',amount=1){const a=Math.max(0,Math.min(1,amount));for(const o of arms){o.shoulder.rotation.set(0,0,0);o.elbow.rotation.set(0,0,0);}head.rotation.set(0,0,0);torso.rotation.set(0,0,0);cape.rotation.set(0,0,0);for(const {leg,knee} of legs){leg.rotation.set(0,0,0);knee.rotation.set(0,0,0);}
 if(name==='ask')name='question';if(name==='discover'||name==='goal')name='point';if(name==='practice')name='present';
 if(name==='sprint'){torso.rotation.x=.22*a;arms[0].shoulder.rotation.x=-.8*a;arms[1].shoulder.rotation.x=.65*a;for(const o of arms)o.elbow.rotation.x=-1.3*a;legs[0].leg.rotation.x=-.8*a;legs[1].leg.rotation.x=.65*a;legs[0].knee.rotation.x=.45*a;legs[1].knee.rotation.x=1.0*a;cape.rotation.x=.28*a;}
 if(name==='celebrate'){for(let i=0;i<2;i++){arms[i].shoulder.rotation.z=(i?1:-1)*2.5*a;arms[i].elbow.rotation.x=-.45*a;}head.rotation.x=-.12*a;}
 if(name==='point'){arms[1].shoulder.rotation.z=1.1*a;arms[1].elbow.rotation.x=-.85*a;}
 if(name==='present'){for(let i=0;i<2;i++){arms[i].shoulder.rotation.z=(i?1:-1)*.35*a;arms[i].elbow.rotation.x=-1.1*a;}}
 if(name==='question'){arms[1].shoulder.rotation.z=.25*a;arms[1].elbow.rotation.x=-2.2*a;arms[0].shoulder.rotation.z=-.40*a;arms[0].elbow.rotation.x=-1.1*a;head.rotation.z=.10*a;}}
 function expression(name='neutral'){name=({curious:'question',confused:'question',excited:'aha',confident:'neutral',determined:'focus',satisfied:'aha'})[name]??name;if(!(name in mouths))name='neutral';for(const [k,m] of Object.entries(mouths))m.visible=k===name;for(let i=0;i<2;i++){brows[i].rotation.z=(i?1:-1)*(name==='focus'?.30:name==='question'?-.28:0);brows[i].position.y=name==='aha'?.36:.33;eyes[i].scale.y=name==='focus'?.035:name==='aha'?.061:.050;}head.rotation.x=name==='focus'?.10:0;}
 pose();expression();return {root,head,torso,hips,arms,legs,pose,expression};
}
