// Pure frame evaluation. No dependency on renderer or wall clock.
export const clamp=x=>Math.max(0,Math.min(1,x));
export const ease=x=>{x=clamp(x);return x*x*x*(x*(6*x-15)+10)};
const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
const vec=v=>Array.isArray(v)&&v.length===3&&v.every(Number.isFinite);
export function validate(e){
 if(!e||e.fps!==30||![[1080,1920],[1920,1080],[1080,1080]].some(([w,h])=>e.width===w&&e.height===h)||!Array.isArray(e.shots)||!e.shots.length||!e.actor?.id||e.world!=='AI_WORKSHOP')throw Error('Unsupported episode format');
 let last=null,ids=new Set(),installed=false;
 for(const s of e.shots){
 if(!s.id||ids.has(s.id)||!Number.isInteger(s.frames)||s.frames<2||s.frames>90||!['walk','inspect','install','celebrate','idle'].includes(s.action)||!['day','golden','dramatic'].includes(s.light)||!s.kind||!s.line||![s.from,s.to,s.camera?.from,s.camera?.to,s.camera?.look].every(vec))throw Error('Invalid shot '+s.id);
 if(last&&(last.kind===s.kind||last.to.some((v,i)=>Math.abs(v-s.from[i])>1e-6)))throw Error('Shot continuity '+s.id);
 if(s.action!=='walk'&&s.from.some((v,i)=>v!==s.to[i]))throw Error('Non-walk moves actor');
 if(s.action==='install'){if(installed)throw Error('Already installed');installed=true;}
 if(s.action==='celebrate'&&!installed)throw Error('Celebrate before installation');
 ids.add(s.id);last=s;
 }return e;
}
export const total=e=>e.shots.reduce((n,s)=>n+s.frames,0);
export function sample(e,frame){
 if(!Number.isInteger(frame)||frame<0||frame>=total(e))throw RangeError('frame');
 let start=0,installed=false,shot;
 for(const s of e.shots){if(frame<start+s.frames){shot=s;break;}if(s.action==='install')installed=true;start+=s.frames;}
 const t=(frame-start)/(shot.frames-1),u=ease(t),sec=frame/e.fps;
 const p=mix(shot.from,shot.to,shot.action==='walk'?t:u);
 const distance=Math.hypot(shot.to[0]-shot.from[0],shot.to[2]-shot.from[2]);
 const walk=shot.action==='walk'&&distance>0;
 const phase=walk?2*Math.PI*distance*t/.65:0;
 const facing=shot.action==='walk'&&shot.to[0]<shot.from[0]?-1:1;
 const attach=shot.action==='install'?ease((t-.18)/.62):installed?1:0;
 const hand=shot.action==='install'?Math.sin(Math.PI*t):shot.action==='inspect'?.45:shot.action==='celebrate'?.85:0;
 return {shot:shot.id,kind:shot.kind,line:shot.line,p,facing,phase,walk,bob:walk?.045*Math.abs(Math.sin(phase)):.015*Math.sin(sec*3),blink:frame%101>=97,hand,emotion:shot.action==='celebrate'?'happy':shot.action==='inspect'?'curious':'neutral',attach,installed:installed||attach>=1,camera:{pos:mix(shot.camera.from,shot.camera.to,u),look:shot.camera.look},light:shot.light,sec};
}
