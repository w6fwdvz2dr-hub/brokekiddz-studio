import * as THREE from 'three';
import {TTFLoader} from 'three/addons/loaders/TTFLoader.js';
import {Font} from 'three/addons/loaders/FontLoader.js';
import {TextGeometry} from 'three/addons/geometries/TextGeometry.js';
const W=1920,H=1080,D=2600;
window.init=(b64,cues,piatto)=>{
 const buf=Uint8Array.from(atob(b64),c=>c.charCodeAt(0)).buffer,font=new Font(new TTFLoader().parse(buf));
 const R=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});R.setSize(W,H);R.setClearColor(0,0);
 R.toneMapping=THREE.NeutralToneMapping;document.body.appendChild(R.domElement);
 const sc=new THREE.Scene(),cam=new THREE.PerspectiveCamera(2*Math.atan(H/2/D)*180/Math.PI,W/H,10,9000);cam.position.z=D;
 const env=new THREE.Scene();env.background=new THREE.Color(0x10201f);
 const strip=(x,y,z,w,h,c,k)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(k),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);env.add(m)};
 strip(6,4,4,2,7,0xfff0d8,9);strip(-7,1,3,1.2,9,0x7fe0d0,6);strip(0,8,0,9,2,0xfff6e8,5);strip(3,-6,3,7,1,0xd02f36,2.5);strip(0,2,9,5,1.2,0xfff6e8,3);
 sc.environment=new THREE.PMREMGenerator(R).fromScene(env,.03).texture;
 const k=new THREE.DirectionalLight(0xfff0dc,2.1);k.position.set(700,900,1500);sc.add(k);
 const face=new THREE.MeshStandardMaterial({color:0xf3efe6,metalness:.25,roughness:.34}),side=new THREE.MeshStandardMaterial({color:0xb8b8b2,metalness:1,roughness:.2});
 const piana=new THREE.MeshBasicMaterial({color:0xf3efe6,side:THREE.DoubleSide,toneMapped:false});
 const capU=(()=>{const g=new TextGeometry('H',{font,size:100,depth:1,bevelEnabled:false});g.computeBoundingBox();return g.boundingBox.max.y/100})();
 const L=[];
 for(const c of cues){const s=c.cap/capU,sm=c.cap<110,ls=[];let x=0;
  for(const ch of c.w){const gl=font.data.glyphs[ch]||font.data.glyphs['?'],adv=gl.ha*s/font.data.resolution;
   if(ch!==' '){const g=piatto?new THREE.ShapeGeometry(font.generateShapes(ch,s),10):new TextGeometry(ch,{font,size:s,depth:c.cap*(sm?.25:.5),curveSegments:10,bevelEnabled:true,bevelThickness:c.cap*.025,bevelSize:c.cap*.014,bevelSegments:4});
    g.translate(-adv/2,-c.cap/2,piatto?0:-c.cap*.15);const m=new THREE.Mesh(g,piatto?piana:[face,side]);sc.add(m);ls.push({m,x:x+adv/2})}
   x+=adv+(sm?c.cap*.06:0)}
  const x0=c.x==='c'?(W-x)/2:c.x;ls.forEach((l,i)=>L.push({...l,i,n:ls.length,c,tx:x0+l.x-W/2,ty:H/2-(c.y-c.cap/2)}))}
 const back=p=>p<.7?1.06*(p/.7)**1.7*(1.7-.7*(p/.7)):1.06-.06*Math.sin((p-.7)/.3*Math.PI/2),cl=v=>Math.min(1,Math.max(0,v));
 let ends=cues.map(c=>c.end);for(let i=ends.length-2;i>=0;i--)ends[i]??=ends[i+1];
 window.draw=t=>{
  cam.position.x=Math.sin(t*1.3)*120;cam.position.y=Math.cos(t*.9)*50;cam.lookAt(0,0,0);
  for(const l of L){const c=l.c,E=ends[cues.indexOf(c)],d=l.i*.03,p=cl((t-c.t+.18-d)/.5),q=cl((t-c.out-l.i*.012)/.22);
   l.m.visible=p>0&&q<1&&t<E;if(!l.m.visible)continue;
   const e=back(p),ex=q*q,ox=c.o[0]-W/2,oy=H/2-c.o[1],w=c.wave?1:.45,sg=l.i%2?1:-1;
   let X=ox+(l.tx-ox)*e,Y=oy+(l.ty-oy)*e+Math.sin(t*5+l.i*.75)*c.cap*.055*w,Z=-500*(1-p),s=.7+.3*Math.min(1,e);
   if(c.oo){X+=(c.oo[0]-W/2-X)*ex;Y+=(H/2-c.oo[1]-Y)*ex;Z-=500*ex;s*=1-.6*ex}
   l.m.position.set(X,Y,Z);l.m.scale.setScalar(s);
   l.m.rotation.set((1-p)*1.1+Math.sin(t*4+l.i*.7)*.13*w,(1-p)*1.9*sg+(piatto?.1:.24)+Math.sin(t*3.2+l.i*.55)*.38*w+ex*1.5,Math.sin(t*3.6+l.i*.9)*.07*w+(1-p)*.5*sg)}
  R.render(sc,cam)};
 window.shot=t=>{window.draw(t);return R.domElement.toDataURL('image/png').slice(22)};
};
