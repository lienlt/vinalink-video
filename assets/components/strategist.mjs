import {C,factory} from './identity.mjs';
// Original stylized articulated mesh study, not a likeness-validated production rig. Y up, +Z forward.
export function createStrategist(THREE){
 const {group,box,ell,tube,ring,rod}=factory(THREE),root=group(null);root.name='CHAR-01-STRATEGIST';
 const hips=group(root,0,1.36,0), torso=group(hips,0,.17,0),head=group(torso,0,.95,0);
 ell(torso,0,.30,0,.34,.50,.19,C.navy);
 ell(torso,0,.38,.16,.20,.38,.055,C.white);
 for(const s of [-1,1]){const lap=box(torso,s*.17,.43,.187,.14,.44,.045,C.navy);lap.rotation.z=s*.24;}
 box(hips,0,0,.02,.53,.22,.30,C.navy);box(hips,0,.09,.175,.49,.075,.035,C.ink);box(hips,0,.09,.203,.10,.09,.025,C.silver);
 const legs=[],arms=[],brows=[],eyes=[];
 for(const s of [-1,1]){
  const leg=group(hips,s*.15,-.07,0);ell(leg,0,-.30,0,.13,.36,.135,C.navy);
  const knee=group(leg,0,-.60,0);ell(knee,0,-.27,0,.112,.31,.12,C.navy);
  ell(knee,0,-.59,.09,.14,.10,.23,C.white);legs.push({leg,knee});
  const shoulder=group(torso,s*.32,.61,0);ell(shoulder,0,-.22,0,.115,.26,.12,C.navy);
  const elbow=group(shoulder,0,-.43,0);ell(elbow,0,-.16,0,.086,.18,.087,C.navy);ell(elbow,0,-.36,0,.08,.13,.065,C.skin);
  if(s===-1)box(elbow,0,-.27,.078,.14,.075,.035,C.ink);arms.push({shoulder,elbow});
 }
 ell(head,0,-.14,0,.12,.17,.10,C.skin);
 ell(head,0,.24,-.04,.365,.43,.29,C.hair);
 ell(head,0,.22,.11,.28,.34,.245,C.skin);
 for(const s of [-1,1]){
  ell(head,s*.28,.09,-.025,.12,.32,.16,C.hair);
  ell(head,s*.27,.17,.08,.05,.09,.055,C.skin);
  ring(head,s*.285,.09,.095,.049,.009,C.silver);
  eyes.push(ell(head,s*.115,.26,.327,.073,.044,.018,C.white));
  ell(head,s*.115,.26,.345,.033,.036,.012,C.eye);
  ell(head,s*.115,.26,.355,.015,.020,.007,C.ink);
  const brow=group(head,s*.115,.33,.32);tube(brow,[[-.065,-.004,0],[0,.013,.014],[.065,-.004,0]],.014,C.hair);brows.push(brow);
  const frame=[[-.085,.05],[.085,.05],[.10,.025],[.09,-.045],[.065,-.062],[-.065,-.062],[-.09,-.045],[-.10,.025],[-.085,.05]].map(([x,y])=>[s*.115+x,.26+y,.36]);
  tube(head,frame,.012,C.execution);
 }
 rod(head,[-.02,.28,.36],[.02,.28,.36],.012,C.execution);
 ell(head,0,.19,.348,.045,.065,.04,C.skin);
 const smile=tube(head,[[-.08,.106,.314],[0,.087,.345],[.08,.106,.314]],.012,0xa34139);
 // Asymmetric swept bob: layered curved locks, no source character mesh.
 for(let i=0;i<5;i++){let m=ell(head,-.16+i*.034,.43-i*.014,.12,.10,.23,.18,i%2?C.hairLight:C.hair);m.rotation.z=-.72;}
 ring(torso,.20,.53,.215,.066,.012,C.strategy);
 rod(torso,[.20,.46,.22],[.20,.60,.22],.009,C.strategy);rod(torso,[.13,.53,.22],[.27,.53,.22],.009,C.strategy);
 function pose(name='neutral',amount=1){const a=Math.max(0,Math.min(1,amount));for(const {shoulder,elbow} of arms){shoulder.rotation.set(0,0,0);elbow.rotation.set(0,0,0);}head.rotation.set(0,0,0);if(name==='point'){arms[1].shoulder.rotation.z=.95*a;arms[1].elbow.rotation.x=-1.0*a;}if(name==='present'){arms[0].shoulder.rotation.z=-.40*a;arms[1].shoulder.rotation.z=.40*a;for(const o of arms)o.elbow.rotation.x=-1.1*a;}if(name==='question'){for(let i=0;i<2;i++){arms[i].shoulder.rotation.z=(i?1:-1)*.65*a;arms[i].elbow.rotation.x=-.8*a;}head.rotation.z=.12*a;}}
 function expression(name='neutral'){head.rotation.x=name==='focus'?.12:0;head.rotation.z=name==='question'?.10:0;smile.scale.y=name==='aha'?1.35:1;for(let i=0;i<2;i++){brows[i].rotation.z=(i?1:-1)*(name==='focus'?.22:name==='question' ? -.25:0);brows[i].position.y=name==='aha'?.36:.33;eyes[i].scale.y=name==='focus'?.031:name==='aha'?.055:.044;}}
 pose();return {root,head,torso,hips,arms,legs,pose,expression};
}
