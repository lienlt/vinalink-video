export const C=Object.freeze({navy:0x142744,blue:0x1e409a,red:0xda1f28,white:0xffffff,surface:0xf5f6f8,strategy:0xf59e0b,execution:0x0284c7,asset:0x10b981,skin:0xf3b69a,hair:0x803b30,hairLight:0xa65a46,ink:0x172033,eye:0x51417e,silver:0xbfc8d3});
export function factory(THREE){
 const mats=new Map();
 function mat(c){if(!mats.has(c))mats.set(c,new THREE.MeshStandardMaterial({color:c,roughness:.76,metalness:0}));return mats.get(c);}
 function mesh(g,c,p,x,y,z){const m=new THREE.Mesh(g,mat(c));m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;p.add(m);return m;}
 function group(p,x=0,y=0,z=0){const g=new THREE.Group();g.position.set(x,y,z);if(p)p.add(g);return g;}
 function box(p,x,y,z,w,h,d,c){return mesh(new THREE.BoxGeometry(w,h,d),c,p,x,y,z);}
 function ell(p,x,y,z,a,b,c,col){const m=mesh(new THREE.SphereGeometry(1,24,16),col,p,x,y,z);m.scale.set(a,b,c);return m;}
 function tube(p,points,r,c){const curve=new THREE.CatmullRomCurve3(points.map(v=>new THREE.Vector3(...v)));return mesh(new THREE.TubeGeometry(curve,24,r,8,false),c,p,0,0,0);}
 function ring(p,x,y,z,r,t,c){return mesh(new THREE.TorusGeometry(r,t,10,32),c,p,x,y,z);}
 function rod(p,a,b,r,c){const u=new THREE.Vector3(...a),v=new THREE.Vector3(...b),d=v.clone().sub(u);const m=mesh(new THREE.CylinderGeometry(r,r,d.length(),12),c,p,...u.clone().add(v).multiplyScalar(.5).toArray());m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize());return m;}
 return {group,box,ell,tube,ring,rod,mat};
}
