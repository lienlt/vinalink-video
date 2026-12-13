import {C,factory} from './identity.mjs';
export function createWorld(THREE){const {group,box,rod,ell}=factory(THREE);
 function platform(kind='execution',w=3.5,d=2){const g=group(null);box(g,0,.10,0,w,.20,d,C[kind]??C.execution);box(g,0,.22,0,w-.12,.06,d-.12,C.surface);return g;}
 function flow(points,color=C.execution){const g=group(null);for(let i=1;i<points.length;i++)rod(g,points[i-1],points[i],.035,color);for(const p of points)ell(g,...p,.07,.07,.07,color);return g;}
 function threeLayers(){const g=group(null);for(const [i,k] of ['asset','execution','strategy'].entries()){const p=platform(k,3.4,1.9);p.position.y=i*.85;g.add(p);}return g;}
 return {platform,flow,threeLayers};
}
