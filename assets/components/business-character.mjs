import {C,factory} from './identity.mjs';
// Shared articulated mesh for CHAR-04 and CHAR-05; original procedural approximation.
export function createBusinessCharacter(THREE,variant){
 const manager=variant==='manager';
 const {group,box,ell,tube,rod}=factory(THREE),root=group(null);
 root.name=manager?'CHAR-05-THE-MANAGER':'CHAR-04-THE-SKEPTIC';
 const jacket=manager?0x253451:0x626573,pants=manager?0x253451:0x292a32,shirt=manager?C.white:0x24252b,hair=0x30252a,shoe=manager?0x49312b:0xe7e9ee;
 const width=manager?1.14:1,hips=group(root,0,1.36,0),torso=group(hips,0,.17,0),head=group(torso,0,.95,0),arms=[],legs=[],brows=[],eyes=[],mouths={};
 ell(torso,0,.32,0,.36*width,.50,.205*width,jacket);
 ell(torso,0,.38,.175,.185,.36,.055,shirt);
 for(const s of [-1,1]){
  const lap=box(torso,s*.18*width,.43,.205,.14,.42,.055,jacket);lap.rotation.z=s*.28;
  if(manager){const collar=box(torso,s*.085,.60,.235,.11,.15,.026,C.white);collar.rotation.z=s*.38;}
  ell(torso,s*.19*width,.19,.194,.022,.022,.014,0x8e8d98);
 }
 if(manager){const tie=box(torso,0,.37,.244,.075,.36,.028,0x694057);tie.rotation.z=.025;box(torso,0,.59,.25,.09,.085,.035,0x694057);}
 box(hips,0,0,0,.53*width,.22,.31,pants);
 for(const s of [-1,1]){
  const leg=group(hips,s*.15*width,-.07,0);ell(leg,0,-.30,0,.14*width,.36,.14,pants);
  const knee=group(leg,0,-.60,0);ell(knee,0,-.26,0,.12*width,.31,.12,pants);
  ell(knee,0,-.59,.10,.145*width,.10,.235,shoe);
  if(!manager)ell(knee,0,-.63,.12,.14,.035,.23,C.white);
  legs.push({leg,knee});
  const shoulder=group(torso,s*.34*width,.61,0);ell(shoulder,0,-.22,0,.12*width,.26,.13,jacket);
  const elbow=group(shoulder,0,-.43,0);ell(elbow,0,-.16,0,.095,.19,.10,jacket);
  if(manager)ell(elbow,0,-.30,0,.093,.045,.10,C.white);
  ell(elbow,0,-.36,0,.085,.12,.075,C.skin);
  if(s===-1)box(elbow,0,-.28,.09,.14,.07,.04,C.ink);
  arms.push({shoulder,elbow});
 }
 ell(head,0,-.12,0,.13,.17,.11,C.skin);
 ell(head,0,.22,.025,.31*width,.345,.265,C.skin);
 ell(head,0,.40,-.065,.33*width,.23,.275,hair);
 for(let i=0;i<6;i++){const lock=ell(head,-.25+i*.085,.48+Math.sin(i*.65)*.055,.08,.105,manager?.135:.19,.20,i===2?0x48343a:hair);lock.rotation.z=manager?-.85:-.60+i*.13;}
 for(const s of [-1,1]){
  ell(head,s*.30*width,.18,.015,.065,.10,.06,C.skin);
  ell(head,s*.28*width,.32,-.06,.075,.14,.15,hair);
  const eyeGroup=group(head,s*.12,.25,.265);eyes.push(eyeGroup);
  ell(eyeGroup,0,0,0,.073,.048,.018,C.white);
  ell(eyeGroup,0,0,.019,.033,.036,.014,0x634538);
  ell(eyeGroup,0,0,.030,.015,.020,.008,C.ink);
  const brow=group(head,s*.12,.335,.27);tube(brow,[[-.067,0,0],[0,.015,.012],[.067,0,0]],.021,hair);brows.push(brow);
  const frame=[[-.09,.055],[.09,.055],[.10,.027],[.09,-.046],[.065,-.059],[-.065,-.059],[-.10,-.035],[-.10,.027],[-.09,.055]].map(([x,y])=>[s*.12+x,.25+y,.31]);
  tube(head,frame,.014,C.ink);rod(head,[s*.22,.27,.30],[s*.30*width,.27,.015],.012,C.ink);
 }
 rod(head,[-.024,.28,.31],[.024,.28,.31],.014,C.ink);
 ell(head,0,.18,.286,.045,.065,.043,C.skin);
 mouths.neutral=tube(head,[[-.075,.095,.27],[0,.087,.29],[.075,.095,.27]],.012,0x843e39);
 mouths.question=tube(head,[[-.065,.08,.27],[0,.105,.29],[.065,.09,.27]],.014,0x843e39);
 mouths.focus=tube(head,[[-.075,.08,.27],[0,.098,.29],[.075,.08,.27]],.014,0x843e39);
 mouths.aha=ell(head,0,.095,.278,.077,.043,.025,0x71342d);
 const aliases=manager?{decisive:'focus',concern:'question',warning:'question',satisfied:'aha',pressure:'focus'}:{skeptical:'question',analyze:'focus',surprised:'aha',unconvinced:'focus',agree:'aha'};
 function expression(name='neutral'){
  name=aliases[name]??name;if(!Object.hasOwn(mouths,name))name='neutral';
  for(const [k,m] of Object.entries(mouths))m.visible=k===name;
  for(let i=0;i<2;i++){const s=i?1:-1;brows[i].rotation.z=s*(name==='focus'?.30:name==='question'?-.26:0);brows[i].position.y=name==='aha'?.37:.335;eyes[i].scale.y=name==='focus'?.72:name==='aha'?1.16:1;}
 }
 function pose(name='neutral',amount=1){
  const a=Number.isFinite(amount)?Math.max(0,Math.min(1,amount)):0;
  for(const {shoulder,elbow} of arms){shoulder.rotation.set(0,0,0);elbow.rotation.set(0,0,0);}
  for(const {leg,knee} of legs){leg.rotation.set(0,0,0);knee.rotation.set(0,0,0);}
  torso.rotation.set(0,0,0);head.rotation.set(0,0,0);
  if(name==='point'||name==='direct'||name==='challenge'){arms[1].shoulder.rotation.z=1.15*a;arms[1].elbow.rotation.x=-.85*a;}
  if(name==='present'||name==='compare'||name==='review'||name==='verify'){for(let i=0;i<2;i++){arms[i].shoulder.rotation.z=(i?1:-1)*.40*a;arms[i].elbow.rotation.x=-1.18*a;}if(name==='verify'||name==='review')head.rotation.x=.12*a;}
  if(name==='question'||name==='think'){arms[1].shoulder.rotation.z=-.25*a;arms[1].elbow.rotation.x=-2.3*a;arms[0].shoulder.rotation.z=.30*a;arms[0].elbow.rotation.x=-1.1*a;head.rotation.z=.14*a;}
  if(name==='decide'||name==='cross-arms'){for(let i=0;i<2;i++){arms[i].shoulder.rotation.z=(i?-1:1)*.62*a;arms[i].elbow.rotation.x=-1.45*a;}}
  if(name==='pressure'){arms[1].shoulder.rotation.z=.15*a;arms[1].elbow.rotation.x=-2.45*a;head.rotation.x=.22*a;torso.rotation.x=.09*a;}
 }
 pose();expression();return {root,head,torso,hips,arms,legs,pose,expression};
}
