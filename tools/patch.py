#!/usr/bin/env python3
# Visual upgrade patch for alamna-virtual-world (run once on the copy).
import pathlib
p = pathlib.Path(__file__).parent.parent / 'game.js'
s = p.read_text()
def rep(old, new, n=1):
    global s
    assert s.count(old) >= n, 'NOT FOUND: ' + old[:90]
    s = s.replace(old, new, n)

# ---------- A. renderer / lights / sky dome / shadows ----------
rep("""const hemi=new THREE.HemisphereLight(0xffffff,0x556677,0.85);scene.add(hemi);
const sun=new THREE.DirectionalLight(0xffffff,0.7);sun.position.set(10,20,8);scene.add(sun);""",
"""const hemi=new THREE.HemisphereLight(0xcfe8ff,0x5a7a4a,0.85);scene.add(hemi);
const sun=new THREE.DirectionalLight(0xfff2d8,0.85);sun.position.set(18,26,12);scene.add(sun);scene.add(sun.target);
renderer.shadowMap.enabled=!(me&&me.lq);renderer.shadowMap.type=THREE.PCFSoftShadowMap;
sun.castShadow=!(me&&me.lq);sun.shadow.mapSize.set(1024,1024);
Object.assign(sun.shadow.camera,{left:-34,right:34,top:34,bottom:-34,near:2,far:90});sun.shadow.bias=-0.0006;sun.shadow.normalBias=0.03;
const skyDome=(()=>{const m=new THREE.Mesh(new THREE.SphereGeometry(150,24,14),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,
uniforms:{top:{value:new THREE.Color(0x3d8fd1)},mid:{value:new THREE.Color(0x8fd3ff)},bot:{value:new THREE.Color(0xe8f6ff)}},
vertexShader:'varying vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
fragmentShader:'uniform vec3 top;uniform vec3 mid;uniform vec3 bot;varying vec3 vP;void main(){float h=normalize(vP).y;vec3 c=h>0.12?mix(mid,top,smoothstep(0.12,0.65,h)):mix(bot,mid,smoothstep(-0.08,0.12,h));gl_FragColor=vec4(c,1.0);}'}));
m.renderOrder=-10;scene.add(m);return m})();""")

# label/emoji textures in sRGB
rep("const t=new THREE.CanvasTexture(cv);t.minFilter=THREE.LinearFilter;",
    "const t=new THREE.CanvasTexture(cv);t.minFilter=THREE.LinearFilter;t.colorSpace=THREE.SRGBColorSpace;")

# ---------- B. avatar atlas + articulated body ----------
helpers = r'''
/* ---- visual upgrade: drawn atlas + articulated avatar ---- */
function shadeC(hex,f){const n=parseInt(String(hex).replace('#',''),16);const r=Math.min(255,((n>>16)&255)*f),g=Math.min(255,((n>>8)&255)*f),b=Math.min(255,(n&255)*f);return 'rgb('+(r|0)+','+(g|0)+','+(b|0)+')'}
const _texCache={};
function cTex(key,w,h,draw){if(_texCache[key])return _texCache[key];const cv=document.createElement('canvas');cv.width=w;cv.height=h;draw(cv.getContext('2d'),w,h);
const t=new THREE.CanvasTexture(cv);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;_texCache[key]=t;return t}
const HAIRC=['#2b2118','#4a2f1d','#141414','#6b4423','#8a5a2b','#3d3d3d','#7a2a1a','#5c3d99'];
function faceTex(hc,hi){return cTex('face'+hc+hi,256,256,(x)=>{
const hair=HAIRC[hi%HAIRC.length];
const gr=x.createLinearGradient(0,0,0,256);gr.addColorStop(0,shadeC(hc,1.06));gr.addColorStop(1,shadeC(hc,0.88));x.fillStyle=gr;x.fillRect(0,0,256,256);
// ears at u=0 (-x) and u=.5 (+x)
x.fillStyle=shadeC(hc,0.9);for(const ex of[0,128,256]){x.beginPath();x.ellipse(ex,140,11,16,0,0,6.29);x.fill()}
// hair: cap + longer at back (u .5..1), fringe above face (face centre u=.25 -> x=64)
x.fillStyle=hair;x.beginPath();x.moveTo(0,0);x.lineTo(256,0);x.lineTo(256,150);
for(let i=0;i<=8;i++)x.lineTo(256-i*12,150+((i%2)?10:-4));
x.lineTo(150,120);x.lineTo(128,86);x.lineTo(112,74);
for(let i=0;i<=6;i++)x.lineTo(112-i*16,66+((i%2)?12:0));
x.lineTo(0,86);x.closePath();x.fill();
x.fillStyle='rgba(255,255,255,.14)';x.beginPath();x.ellipse(64,34,52,20,-0.2,0,6.29);x.fill();
// face
const eye=(ex)=>{x.fillStyle='#fff';x.beginPath();x.ellipse(ex,124,11,14,0,0,6.29);x.fill();
x.fillStyle='#4a2c14';x.beginPath();x.arc(ex,126,6.4,0,6.29);x.fill();x.fillStyle='#141414';x.beginPath();x.arc(ex,126,3.2,0,6.29);x.fill();
x.fillStyle='#fff';x.beginPath();x.arc(ex+2.4,122,2,0,6.29);x.fill()};
eye(42);eye(86);
x.strokeStyle=shadeC(hair,0.8);x.lineWidth=5;x.lineCap='round';
x.beginPath();x.moveTo(30,104);x.quadraticCurveTo(42,98,54,103);x.stroke();
x.beginPath();x.moveTo(74,103);x.quadraticCurveTo(86,98,98,104);x.stroke();
x.strokeStyle='rgba(120,70,40,.55)';x.lineWidth=3.4;x.beginPath();x.moveTo(64,132);x.quadraticCurveTo(69,146,63,150);x.stroke();
x.fillStyle='rgba(255,120,130,.4)';for(const cx of[28,100]){x.beginPath();x.ellipse(cx,152,10,6,0,0,6.29);x.fill()}
x.fillStyle='#8a3324';x.beginPath();x.ellipse(64,168,15,9,0,0.15,Math.PI-0.15);x.closePath();x.fill();
x.fillStyle='#fff';x.fillRect(52,161,24,5);
x.fillStyle='#e56b7a';x.beginPath();x.ellipse(64,173,8,4,0,0,6.29);x.fill();
x.fillStyle='rgba(120,70,40,.5)';for(const[fx,fy]of[[46,148],[52,151],[76,151],[82,148]]){x.beginPath();x.arc(fx,fy,1.6,0,6.29);x.fill()}
})}
function shirtTex(bc){return cTex('shirt'+bc,256,256,(x)=>{
const gr=x.createLinearGradient(0,0,0,256);gr.addColorStop(0,shadeC(bc,1.12));gr.addColorStop(0.75,bc);gr.addColorStop(1,shadeC(bc,0.82));
x.fillStyle=gr;x.fillRect(0,0,256,256);
// side shading (u .25/.75) + centre light front/back
for(const sx of[64,192]){const g2=x.createLinearGradient(sx-34,0,sx+34,0);g2.addColorStop(0,'rgba(0,0,0,0)');g2.addColorStop(0.5,'rgba(0,0,0,.22)');g2.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g2;x.fillRect(sx-34,0,68,256)}
x.fillStyle='rgba(255,255,255,.85)';x.fillRect(0,148,256,13);x.fillStyle=shadeC(bc,0.55);x.fillRect(0,161,256,6);
// collar V at front (u=0 wrap) and round collar at back (u=.5)
x.fillStyle=shadeC(bc,0.6);for(const cx of[0,256]){x.beginPath();x.moveTo(cx-26,0);x.lineTo(cx+26,0);x.lineTo(cx,44);x.closePath();x.fill()}
x.beginPath();x.ellipse(128,2,26,15,0,0,3.15);x.fill();
// chest emblem front + back
const emblem=(cx)=>{x.fillStyle='rgba(255,255,255,.92)';x.beginPath();x.arc(cx,104,27,0,6.29);x.fill();
x.fillStyle=bc;x.beginPath();for(let i=0;i<10;i++){const a=-1.57+i*0.628,r=i%2?9:20;const px=cx+Math.cos(a)*r,py=104+Math.sin(a)*r;i?x.lineTo(px,py):x.moveTo(px,py)}x.closePath();x.fill()};
emblem(0);emblem(256);emblem(128);
// pocket + stitching
x.strokeStyle='rgba(0,0,0,.28)';x.lineWidth=2.4;x.strokeRect(20,182,30,30);x.beginPath();x.moveTo(20,190);x.lineTo(50,190);x.stroke();
// belt
x.fillStyle='#33302c';x.fillRect(0,222,256,34);x.fillStyle='#ffd43b';for(const cx of[0,256])x.fillRect(cx-13,229,26,20);
x.fillStyle='#33302c';for(const cx of[0,256])x.fillRect(cx-7,234,14,10);
})}
const PANTC=[0x2f4a7a,0x3a3f4a,0x5c4a33,0x274e43,0x6b2d3b,0x2b2d42];
function ell(r,sx,sy,sz,c,x=0,y=0,z=0,em){const m=mesh(G.sph(r,16),c,x,y,z,em);m.scale.set(sx,sy,sz);return m}
function mergeKids(gr){const P=[],N=[],C=[],rm=[];
for(const o of gr.children){if(!o.isMesh||!o.material.isMeshLambertMaterial||o.material.map)continue;
o.updateMatrix();const geo=(o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone());geo.applyMatrix4(o.matrix);
const pa=geo.attributes.position.array,na=geo.attributes.normal.array,col=o.material.color,em=o.material.emissive;
const r=Math.min(1,col.r+em.r),gg=Math.min(1,col.g+em.g),b=Math.min(1,col.b+em.b);
P.push(pa);N.push(na);const ca=new Float32Array(pa.length);for(let i=0;i<pa.length;i+=3){ca[i]=r;ca[i+1]=gg;ca[i+2]=b}C.push(ca);rm.push(o)}
if(!rm.length)return;const cat=(arr)=>{let t=0;for(const a of arr)t+=a.length;const r=new Float32Array(t);let i=0;for(const a of arr){r.set(a,i);i+=a.length}return r};
for(const o of rm)gr.remove(o);
const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(cat(P),3));geo.setAttribute('normal',new THREE.BufferAttribute(cat(N),3));geo.setAttribute('color',new THREE.BufferAttribute(cat(C),3));
const m=new THREE.Mesh(geo,AVM);m.castShadow=true;gr.add(m)}
'''
rep("function buildAvatar(a){", helpers + "function buildAvatar(a){")

old_body = """const bc=BODY[a.b%BODY.length]||BODY[0],hc=HEAD[a.h%HEAD.length]||HEAD[0];
const body=mesh(G.cyl(0.3,0.4,0.9),bc,0,0.75,0);g.add(body);
const head=mesh(G.sph(0.36),hc,0,1.5,0);g.add(head);
g.add(mesh(G.sph(0.06,8),0x111111,-0.13,1.55,0.31),mesh(G.sph(0.06,8),0x111111,0.13,1.55,0.31));
g.add(mesh(G.box(0.18,0.03,0.02),0x7a2a2a,0,1.4,0.34));
const arms=[];for(const sx of[-1,1]){const ar=new THREE.Group();ar.position.set(sx*0.4,1.1,0);ar.add(mesh(G.cyl(0.08,0.08,0.55,6),bc,0,-0.25,0),mesh(G.sph(0.09,6),hc,0,-0.55,0));g.add(ar);arms.push(ar)}
g.userData.arms=arms;
const fl=mesh(G.box(0.2,0.14,0.3),0x222222,-0.17,0.07,0.04),fr=mesh(G.box(0.2,0.14,0.3),0x222222,0.17,0.07,0.04);g.add(fl,fr);
g.userData.feet=[fl,fr];g.userData.body=body;"""
new_body = """const bc=BODY[a.b%BODY.length]||BODY[0],hc=HEAD[a.h%HEAD.length]||HEAD[0];
const pc=PANTC[(a.b|0)%PANTC.length],hcc=parseInt(hc.slice(1),16),bcc=parseInt(bc.slice(1),16);
/* torso group (pivot at hips) */
const torso=new THREE.Group();torso.position.y=0.92;g.add(torso);
const chest=new THREE.Mesh(new THREE.CylinderGeometry(0.295,0.355,0.6,20),new THREE.MeshLambertMaterial({map:shirtTex(bc)}));
chest.position.y=0.27;chest.scale.set(1.12,1,0.8);chest.castShadow=true;torso.add(chest);
torso.add(ell(0.3,1.14,0.62,0.84,pc,0,0.0,0));                    // hips / pants top
torso.add(ell(0.13,1,0.8,1,bcc,-0.37,0.47,0),ell(0.13,1,0.8,1,bcc,0.37,0.47,0)); // shoulder caps
torso.add(mesh(G.cyl(0.1,0.12,0.16,10),hcc,0,0.58,0));           // neck
mergeKids(torso);
/* head group */
const headG=new THREE.Group();headG.position.y=0.6;torso.add(headG);
const head=new THREE.Mesh(G.sph(0.335,22),new THREE.MeshLambertMaterial({map:faceTex(hc,a.b|0)}));
head.position.y=0.13;head.scale.set(0.94,1.04,0.98);head.castShadow=true;headG.add(head);
headG.add(ell(0.055,0.55,0.85,0.7,hcc,-0.315,0.1,0),ell(0.055,0.55,0.85,0.7,hcc,0.315,0.1,0)); // ears
headG.add(ell(0.045,0.8,1,0.9,hcc,0,0.05,0.325));               // nose
mergeKids(headG);
/* arms: shoulder -> elbow -> hand */
const arms=[],elbows=[];
for(const sx of[-1,1]){const ar=new THREE.Group();ar.position.set(sx*0.4,0.47,0);ar.rotation.z=sx*0.13;
ar.add(mesh(G.cyl(0.095,0.08,0.2,10),bcc,0,-0.09,0));           // sleeve
ar.add(mesh(G.cyl(0.078,0.07,0.18,10),hcc,0,-0.26,0));          // upper arm skin
mergeKids(ar);
const el=new THREE.Group();el.position.y=-0.35;el.rotation.x=-0.18;ar.add(el);
el.add(ell(0.072,1,1,1,hcc,0,0,0));
el.add(mesh(G.cyl(0.068,0.058,0.26,10),hcc,0,-0.14,0));         // forearm
el.add(ell(0.085,0.85,1.15,0.95,hcc,0,-0.32,0.01));            // hand
mergeKids(el);torso.add(ar);arms.push(ar);elbows.push(el)}
/* legs: hip -> knee -> shoe */
const legs=[],knees=[],feet=[];
for(const sx of[-1,1]){const lg=new THREE.Group();lg.position.set(sx*0.165,0.9,0);
lg.add(mesh(G.cyl(0.115,0.09,0.42,12),pc,0,-0.2,0));            // thigh
lg.add(ell(0.115,1,0.75,1,pc,0,-0.02,0));
mergeKids(lg);
const kn=new THREE.Group();kn.position.y=-0.42;lg.add(kn);
kn.add(ell(0.088,1,1,1,pc,0,0,0));                              // knee
kn.add(mesh(G.cyl(0.082,0.066,0.36,12),pc,0,-0.19,0));          // shin
const shoe=ell(0.11,0.95,0.62,1.65,0xf1f3f5,0,-0.43,0.07);kn.add(shoe);
kn.add(mesh(G.box(0.19,0.05,0.34),bcc,0,-0.485,0.07));          // sole stripe
kn.add(mesh(G.box(0.17,0.045,0.1),0xffffff,0,-0.4,0.2));        // toe cap
mergeKids(kn);g.add(lg);legs.push(lg);knees.push(kn);feet.push(shoe)}
g.userData.arms=arms;g.userData.elbows=elbows;g.userData.legs=legs;g.userData.knees=knees;
g.userData.feet=feet;g.userData.body=chest;g.userData.torso=torso;g.userData.headG=headG;"""
rep(old_body, new_body)

# blob shadow softer/smaller (real shadows now)
rep("const sh=new THREE.Mesh(new THREE.CircleGeometry(0.5,16),new THREE.MeshBasicMaterial({color:0,transparent:true,opacity:0.25}));",
    "const sh=new THREE.Mesh(new THREE.CircleGeometry(0.42,16),new THREE.MeshBasicMaterial({color:0,transparent:true,opacity:0.16}));")

# ---------- C. walk / idle / dance animation ----------
rep("const f=this.av.userData.feet,ar=this.av.userData.arms,pet=this.av.userData.pet;",
    "const ar=this.av.userData.arms,pet=this.av.userData.pet,lg=this.av.userData.legs||[],kn=this.av.userData.knees||[],el=this.av.userData.elbows||[],tor=this.av.userData.torso,hg=this.av.userData.headG;")
rep("""if(this.dance>0){this.dance-=dt;this.av.rotation.y+=dt*7;this.av.position.y=Math.abs(Math.sin(t*10))*0.15;ar[0].rotation.z=2.4+Math.sin(t*14)*0.4;ar[1].rotation.z=-2.4-Math.sin(t*14)*0.4;if(this.dance<=0){this.av.rotation.y=0;ar[0].rotation.z=ar[1].rotation.z=0}}
else if(this.moving){ar[0].rotation.x=Math.sin(this.phase)*0.7;ar[1].rotation.x=-Math.sin(this.phase)*0.7}else{ar[0].rotation.x*=0.8;ar[1].rotation.x*=0.8;ar[0].rotation.z=ar[1].rotation.z=0}
if(this.moving&&this.dance<=0){this.phase+=dt*11;f[0].position.z=0.04+Math.sin(this.phase)*0.18;f[1].position.z=0.04-Math.sin(this.phase)*0.18;this.av.position.y=Math.abs(Math.sin(this.phase))*0.08}
else if(this.dance<=0){f[0].position.z=f[1].position.z=0.04;this.av.position.y*=0.8}""",
"""if(this.dance>0){this.dance-=dt;this.av.rotation.y+=dt*7;this.av.position.y=Math.abs(Math.sin(t*10))*0.16;
ar[0].rotation.z=-2.5+Math.sin(t*14)*0.45;ar[1].rotation.z=2.5-Math.sin(t*14)*0.45;ar[0].rotation.x=ar[1].rotation.x=0;
if(lg[0]){lg[0].rotation.x=Math.sin(t*10)*0.5;lg[1].rotation.x=-Math.sin(t*10)*0.5;kn[0].rotation.x=0.4+Math.max(0,Math.cos(t*10))*0.7;kn[1].rotation.x=0.4+Math.max(0,-Math.cos(t*10))*0.7}
if(tor){tor.rotation.z=Math.sin(t*10)*0.14;tor.rotation.x=0.05}
if(this.dance<=0){this.av.rotation.y=0;this.av.position.y=0;ar[0].rotation.z=-0.13;ar[1].rotation.z=0.13;if(lg[0])lg[0].rotation.x=lg[1].rotation.x=kn[0].rotation.x=kn[1].rotation.x=0;if(tor)tor.rotation.z=tor.rotation.x=0}}
else if(this.moving){this.phase+=dt*10.5;const s=Math.sin(this.phase),c=Math.cos(this.phase);
if(lg[0]){lg[0].rotation.x=-s*0.62;lg[1].rotation.x=s*0.62;
kn[0].rotation.x=0.06+Math.max(0,-c)*0.95;kn[1].rotation.x=0.06+Math.max(0,c)*0.95}
ar[0].rotation.x=s*0.55;ar[1].rotation.x=-s*0.55;ar[0].rotation.z=-0.13;ar[1].rotation.z=0.13;
if(el[0]){el[0].rotation.x=-0.3-Math.max(0,s)*0.45;el[1].rotation.x=-0.3-Math.max(0,-s)*0.45}
if(tor){tor.rotation.x=0.1;tor.rotation.y=s*0.09;tor.rotation.z=c*0.035}
if(hg)hg.rotation.x=-0.06+Math.abs(c)*0.04;
this.av.position.y=Math.abs(c)*0.055}
else{const k=Math.min(1,dt*7),br=Math.sin(t*2.1+this.phase);
ar[0].rotation.x+=(br*0.045-ar[0].rotation.x)*k;ar[1].rotation.x+=(-br*0.045-ar[1].rotation.x)*k;
ar[0].rotation.z+=(-0.13-ar[0].rotation.z)*k;ar[1].rotation.z+=(0.13-ar[1].rotation.z)*k;
if(el[0]){el[0].rotation.x+=(-0.18-el[0].rotation.x)*k;el[1].rotation.x+=(-0.18-el[1].rotation.x)*k}
if(lg[0]){lg[0].rotation.x*=1-k;lg[1].rotation.x*=1-k;kn[0].rotation.x*=1-k;kn[1].rotation.x*=1-k}
if(tor){tor.rotation.x*=1-k;tor.rotation.y*=1-k;tor.rotation.z=br*0.012;tor.scale.y=1+br*0.008}
if(hg){hg.rotation.y=Math.sin(t*0.55+this.phase)*0.16;hg.rotation.x*=1-k}
this.av.position.y*=0.8}""")

# ---------- D. mergeStatic shadows ----------
rep("function mergeStatic(root){", "function mergeStatic(root,cast){")
rep("const m=new THREE.Mesh(g,b.m);root.add(m)}",
    "const m=new THREE.Mesh(g,b.m);m.receiveShadow=true;if(cast)m.castShadow=true;root.add(m)}")
rep('if(typeof benchesBuild==="function")benchesBuild(g);mergeStatic(g);room.group=g;',
    'if(typeof benchesBuild==="function")benchesBuild(g);mergeStatic(g,true);room.group=g;')

# ---------- E. ground / plaza textures & props ----------
rep("""function grassTex(){const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');x.fillStyle='#5aa85c';x.fillRect(0,0,128,128);const r=mulberry(5);for(let i=0;i<900;i++){x.fillStyle=['#4f9a52','#63b366','#6bbd6e','#4a8f4d'][i&3];x.fillRect(r()*128,r()*128,2+r()*3,2+r()*3)}for(let i=0;i<30;i++){x.fillStyle=['#fff','#ffd43b','#ff8787'][i%3];x.fillRect(r()*128,r()*128,2,2)}
const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(24,24);return t}""",
"""function grassTex(){return cTex('grass',256,256,(x)=>{x.fillStyle='#57a75a';x.fillRect(0,0,256,256);const r=mulberry(5);
for(let i=0;i<46;i++){x.fillStyle=['rgba(70,150,74,.5)','rgba(96,182,96,.45)','rgba(64,140,70,.5)'][i%3];x.beginPath();x.ellipse(r()*256,r()*256,18+r()*38,12+r()*26,r()*3,0,6.29);x.fill()}
x.lineCap='round';for(let i=0;i<2600;i++){x.strokeStyle=['#4c9a50','#67bc6a','#79c97c','#458c49'][i&3];x.lineWidth=1.6;const px=r()*256,py=r()*256;x.beginPath();x.moveTo(px,py);x.lineTo(px+(r()-0.5)*5,py-4-r()*6);x.stroke()}
for(let i=0;i<36;i++){x.fillStyle=['#ffffff','#ffd43b','#ff9db0'][i%3];x.beginPath();x.arc(r()*256,r()*256,2.1,0,6.29);x.fill()}})}
function paveTex(){return cTex('pave',512,512,(x)=>{const r=mulberry(9);x.fillStyle='#d8cfba';x.fillRect(0,0,512,512);
for(let ring=0;ring<7;ring++){const rad=36+ring*36,n=8+ring*6;
for(let i=0;i<n;i++){const a0=i/n*6.283,a1=(i+0.94)/n*6.283;x.fillStyle=['#ddd3bd','#d2c6ab','#e4dac4','#cbbfa2'][(i+ring)%4];
x.beginPath();x.arc(256,256,rad+32,a0,a1);x.arc(256,256,rad,a1,a0,true);x.closePath();x.fill()}}
x.strokeStyle='rgba(120,105,80,.55)';x.lineWidth=2.4;for(let ring=0;ring<8;ring++){x.beginPath();x.arc(256,256,36+ring*36,0,6.29);x.stroke()}
x.strokeStyle='rgba(160,90,60,.8)';x.lineWidth=7;x.beginPath();x.arc(256,256,150,0,6.29);x.stroke();
x.strokeStyle='rgba(70,120,170,.75)';x.lineWidth=5;x.beginPath();x.arc(256,256,222,0,6.29);x.stroke();
for(let i=0;i<1600;i++){x.fillStyle=r()>0.5?'rgba(110,95,70,.18)':'rgba(255,252,240,.2)';x.fillRect(r()*512,r()*512,2.4,2.4)}})}
function pathTex(){const t=cTex('path',256,256,(x)=>{const r=mulberry(4);x.fillStyle='#cdbfa4';x.fillRect(0,0,256,256);
for(let j=0;j<4;j++)for(let i=0;i<4;i++){x.fillStyle=['#d6c8ab','#c6b593','#ded0b2'][(i+j)%3];x.fillRect(i*64+3,j*64+3,58,58)}
x.strokeStyle='rgba(115,98,72,.6)';x.lineWidth=3;for(let i=0;i<=4;i++){x.beginPath();x.moveTo(i*64,0);x.lineTo(i*64,256);x.stroke();x.beginPath();x.moveTo(0,i*64);x.lineTo(256,i*64);x.stroke()}
for(let i=0;i<700;i++){x.fillStyle='rgba(110,95,70,.16)';x.fillRect(r()*256,r()*256,2.2,2.2)}});
t.wrapS=t.wrapT=THREE.RepeatWrapping;return t}
function facadeTex(col,seed){return cTex('fac'+col+seed,256,256,(x)=>{const r=mulberry(seed);
const hex='#'+col.toString(16).padStart(6,'0');const gr=x.createLinearGradient(0,0,0,256);
gr.addColorStop(0,shadeC(hex,1.1));gr.addColorStop(1,shadeC(hex,0.8));x.fillStyle=gr;x.fillRect(0,0,256,256);
for(let i=0;i<900;i++){x.fillStyle=r()>0.5?'rgba(255,255,255,.06)':'rgba(0,0,0,.06)';x.fillRect(r()*256,r()*256,3,3)}
x.fillStyle='rgba(255,255,255,.75)';x.fillRect(0,0,256,10);x.fillStyle='rgba(0,0,0,.2)';x.fillRect(0,10,256,4);
for(let fy=0;fy<3;fy++)for(let fx=0;fx<3;fx++){const wx=26+fx*76,wy=30+fy*62;
x.fillStyle='#f4f6f8';x.fillRect(wx-4,wy-4,52,48);
const lit=r()>0.62;x.fillStyle=lit?'#ffe9a3':'#7fb8d8';x.fillRect(wx,wy,44,40);
x.fillStyle='rgba(255,255,255,.5)';x.beginPath();x.moveTo(wx,wy+40);x.lineTo(wx+20,wy);x.lineTo(wx+32,wy);x.lineTo(wx+12,wy+40);x.closePath();x.fill();
x.fillStyle='#f4f6f8';x.fillRect(wx+20,wy,4,40);x.fillRect(wx,wy+18,44,4);
x.fillStyle='rgba(0,0,0,.18)';x.fillRect(wx-4,wy+44,52,5)}
x.fillStyle='#5c3d1e';x.fillRect(104,204,48,52);x.fillStyle='#74c0fc';x.fillRect(112,212,32,20);
x.fillStyle='#ffd43b';x.beginPath();x.arc(144,234,3.4,0,6.29);x.fill();
for(let i=0;i<6;i++){x.fillStyle=i%2?'#e03131':'#f8f9fa';x.beginPath();x.moveTo(92+i*12,196);x.lineTo(104+i*12,196);x.lineTo(108+i*12,210);x.lineTo(88+i*12,210);x.closePath();x.fill()}})}
function woodTex(){const t=cTex('wood',256,256,(x)=>{const r=mulberry(6);x.fillStyle='#b9b9b9';x.fillRect(0,0,256,256);
for(let j=0;j<6;j++){x.fillStyle=['#c4c4c4','#adadad','#bababa'][j%3];x.fillRect(0,j*43,256,41);
x.strokeStyle='rgba(70,70,70,.35)';x.lineWidth=1.4;for(let i=0;i<7;i++){x.beginPath();const yy=j*43+6+r()*32;x.moveTo(0,yy);x.bezierCurveTo(80,yy+r()*4-2,170,yy+r()*4-2,256,yy);x.stroke()}
x.fillStyle='rgba(60,60,60,.55)';x.fillRect(0,j*43+41,256,2);x.fillRect(r()*256,j*43,2,41)}});
t.wrapS=t.wrapT=THREE.RepeatWrapping;return t}
function wallTex(){const t=cTex('wallp',256,256,(x)=>{x.fillStyle='#e8e8e8';x.fillRect(0,0,256,256);
x.fillStyle='rgba(120,120,140,.16)';for(let j=0;j<8;j++)for(let i=0;i<8;i++){const px=i*32+(j%2)*16,py=j*32;
x.beginPath();x.moveTo(px,py+6);x.lineTo(px+7,py+16);x.lineTo(px,py+26);x.lineTo(px-7,py+16);x.closePath();x.fill()}
x.fillStyle='rgba(0,0,0,.1)';x.fillRect(0,238,256,18)});
t.wrapS=t.wrapT=THREE.RepeatWrapping;return t}""")

# plaza ground + paving + paths + fountain
rep("""ground=mesh(new THREE.CircleGeometry(40,48),0x58a85a,0,0,0);ground.material=new THREE.MeshLambertMaterial({map:grassTex()});ground.rotation.x=-Math.PI/2;g.add(ground);
const pl=mesh(new THREE.CircleGeometry(12,40),0xd9d2c3,0,0.02,0);pl.rotation.x=-Math.PI/2;g.add(pl);
const pl2=mesh(new THREE.RingGeometry(6.4,7,40),0xb8a98f,0,0.03,0);pl2.rotation.x=-Math.PI/2;g.add(pl2);
g.add(mesh(G.cyl(3,3.2,0.5,24),0x9aa3ad,0,0.25,0));
const w=mesh(G.cyl(2.6,2.6,0.3,24),0x4dabf7,0,0.5,0);g.add(w);fountainWater=w;
g.add(mesh(G.cyl(0.35,0.5,2,10),0xced4da,0,1.2,0),mesh(G.sph(0.55),0x74c0fc,0,2.4,0));""",
"""ground=mesh(new THREE.CircleGeometry(40,56),0x58a85a,0,0,0);const gt=grassTex();gt.wrapS=gt.wrapT=THREE.RepeatWrapping;gt.repeat.set(26,26);
ground.material=new THREE.MeshLambertMaterial({map:gt});ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;g.add(ground);
const pl=mesh(new THREE.CircleGeometry(12,48),0xd9d2c3,0,0.02,0);pl.material=new THREE.MeshLambertMaterial({map:paveTex()});pl.rotation.x=-Math.PI/2;pl.receiveShadow=true;g.add(pl);
const pt=pathTex();
for(const[px,pz,rot,len]of[[0,-14.6,0,6],[0,14.6,0,6],[14.6,0,1.5708,6],[-14.6,0,1.5708,6],[10.4,10.4,0.785,5],[-10.4,10.4,-0.785,5],[10.4,-10.4,-0.785,5],[-10.4,-10.4,0.785,5]]){
const pa=new THREE.Mesh(new THREE.PlaneGeometry(3.1,len),new THREE.MeshLambertMaterial({map:pt}));
pa.rotation.x=-Math.PI/2;pa.rotation.z=rot;pa.position.set(px,0.012,pz);pa.receiveShadow=true;g.add(pa)}
/* fountain: tiered basin + falling water */
g.add(mesh(G.cyl(3.15,3.4,0.55,28),0x9aa3ad,0,0.27,0));
const frim=new THREE.Mesh(new THREE.TorusGeometry(3.05,0.17,10,36),M(0xb9c2cc));frim.rotation.x=Math.PI/2;frim.position.y=0.58;g.add(frim);
const w=mesh(G.cyl(2.85,2.85,0.16,28),0x3d9be9,0,0.52,0,0x0b3d66);g.add(w);fountainWater=w;
g.add(mesh(G.cyl(0.3,0.55,1.5,12),0xced4da,0,1.15,0),mesh(G.cyl(1.25,0.8,0.32,20),0xb9c2cc,0,1.95,0),mesh(G.cyl(0.16,0.26,0.8,10),0xced4da,0,2.4,0),mesh(G.sph(0.34,14),0x74c0fc,0,2.95,0,0x1c5a8a));
const fall=new THREE.Mesh(new THREE.CylinderGeometry(1.15,2.5,1.35,24,1,true),new THREE.MeshLambertMaterial({color:0xa5d8ff,transparent:true,opacity:0.32,side:THREE.DoubleSide,depthWrite:false}));
fall.position.y=1.25;fall.userData.keep=true;g.add(fall);
for(let i=0;i<10;i++){const a=i/10*6.283;g.add(mesh(G.sph(0.13,7),0xd6f0ff,Math.cos(a)*2.45,0.66,Math.sin(a)*2.45,0x3d7ab8))}""")

# trees: ellipsoid canopies
rep("""t.add(mesh(G.cyl(0.18,0.25,1.4,6),0x7b4a2a,0,0.7,0),mesh(G.cone(1.1,2,7),0x2b8a3e,0,2.1,0),mesh(G.cone(0.85,1.6,7),0x37b24d,0,3.0,0));g.add(t)}""",
"""t.add(mesh(G.cyl(0.14,0.28,1.7,8),0x7b4a2a,0,0.85,0));
const cg=[0x2b8a3e,0x37b24d,0x2f9e44,0x40c057][i%4];
const c1=mesh(G.sph(1.25,14),cg,0,2.6,0);c1.scale.set(1,0.92,1);t.add(c1);
const c2=mesh(G.sph(0.9,12),[0x37b24d,0x51cf66,0x2b8a3e][i%3],0.75,2.1,0.3);c2.scale.set(1,0.85,1);t.add(c2);
const c3=mesh(G.sph(0.8,12),[0x2f9e44,0x2b8a3e,0x69db7c][i%3],-0.72,2.25,-0.25);c3.scale.set(1,0.85,1);t.add(c3);
if(i%3===0)for(let k=0;k<7;k++){const a=rng()*6.283;t.add(mesh(G.sph(0.1,7),0xff6b6b,Math.cos(a)*1.15,2.3+rng()*0.9,Math.sin(a)*1.15,0x7a1010))}
g.add(t)}""")

# lamps: lantern style
rep("""const l=new THREE.Group();l.position.set(x,0,z);l.add(mesh(G.cyl(0.07,0.09,3,6),0x343a40,0,1.5,0));
const bulb=new THREE.Mesh(G.sph(0.25,10),new THREE.MeshBasicMaterial({color:0x777755}));bulb.position.y=3.1;l.add(bulb);lamps.push(bulb);g.add(l)}""",
"""const l=new THREE.Group();l.position.set(x,0,z);
l.add(mesh(G.cyl(0.16,0.22,0.35,10),0x343a40,0,0.17,0),mesh(G.cyl(0.055,0.075,2.9,8),0x2b3038,0,1.65,0));
l.add(mesh(G.box(0.44,0.06,0.44),0x2b3038,0,3.42,0),mesh(G.cone(0.36,0.3,4),0x2b3038,0,3.6,0));
for(const[cx,cz]of[[-0.19,-0.19],[0.19,-0.19],[-0.19,0.19],[0.19,0.19]])l.add(mesh(G.box(0.05,0.5,0.05),0x2b3038,cx,3.15,cz));
const bulb=new THREE.Mesh(G.box(0.34,0.44,0.34),new THREE.MeshBasicMaterial({color:0x777755}));bulb.position.y=3.15;l.add(bulb);lamps.push(bulb);g.add(l)}""")

# benches: slats
rep("""const b=new THREE.Group();b.position.set(x,0,z);b.rotation.y=-an+Math.PI/2;b.add(mesh(G.box(1.8,0.12,0.5),0x8d5524,0,0.5,0),mesh(G.box(1.8,0.45,0.1),0x8d5524,0,0.8,-0.22),mesh(G.box(0.1,0.5,0.4),0x555,-0.8,0.25,0),mesh(G.box(0.1,0.5,0.4),0x555,0.8,0.25,0));g.add(b)}""",
"""const b=new THREE.Group();b.position.set(x,0,z);b.rotation.y=-an+Math.PI/2;
for(let k=0;k<3;k++)b.add(mesh(G.box(1.9,0.07,0.15),k%2?0xa9744f:0x8d5524,0,0.52,-0.17+k*0.17));
for(let k=0;k<3;k++){const bk=mesh(G.box(1.9,0.13,0.06),k%2?0x8d5524:0xa9744f,0,0.78+k*0.2,-0.3-k*0.045);bk.rotation.x=-0.22;b.add(bk)}
for(const sx of[-0.82,0.82]){b.add(mesh(G.box(0.09,0.52,0.5),0x343a40,sx,0.26,0),mesh(G.box(0.09,0.75,0.09),0x343a40,sx,0.85,-0.36))}
g.add(b)}""")

# buildings: facade atlas + pyramid roofs
rep("""const b=new THREE.Group();b.position.set(x,0,z);b.rotation.y=-an;b.add(mesh(G.box(6,h,6),cols[i%5],0,h/2,0),mesh(G.box(6.4,0.5,6.4),0x495057,0,h+0.25,0));
for(let k=0;k<3;k++){const w=new THREE.Mesh(G.box(0.9,1,0.1),winMat);w.position.set(-1.6+k*1.6,h*0.55,-3.05);b.add(w)}g.add(b)}""",
"""const b=new THREE.Group();b.position.set(x,0,z);b.rotation.y=-an+Math.PI;
const bm=new THREE.Mesh(G.box(6,h,6),new THREE.MeshLambertMaterial({map:facadeTex(cols[i%5],i*7+3)}));
bm.position.y=h/2;bm.castShadow=true;bm.receiveShadow=true;b.add(bm);
b.add(mesh(G.box(6.5,0.35,6.5),0xf1f3f5,0,h+0.17,0));
const roof=mesh(G.cone(4.6,1.9,4),[0xc92a2a,0x1971c2,0xe8590c,0x5f3dc4,0x2b8a3e][i%5],0,h+1.3,0);roof.rotation.y=Math.PI/4;b.add(roof);
b.add(mesh(G.cyl(0.09,0.09,1.1,6),0x868e96,1.8,h+1.2,1.2));
g.add(b)}""")

# flower beds + hedges + rocks (append after scattered flowers line)
rep("""for(let i=0;i<14;i++){const an=rng()*6.283,r=4+rng()*9;g.add(mesh(G.sph(0.12,6),[0xff6b6b,0xffd43b,0xf783ac,0xffffff][i%4],Math.cos(an)*r*1.9,0.12,Math.sin(an)*r*1.9))}""",
"""for(let i=0;i<14;i++){const an=rng()*6.283,r=4+rng()*9;g.add(mesh(G.sph(0.12,6),[0xff6b6b,0xffd43b,0xf783ac,0xffffff][i%4],Math.cos(an)*r*1.9,0.12,Math.sin(an)*r*1.9))}
for(let i=0;i<8;i++){const an=i/8*6.283+0.39,x=Math.cos(an)*13.6,z=Math.sin(an)*13.6;
const bed=new THREE.Group();bed.position.set(x,0,z);bed.rotation.y=-an;
const soil=mesh(G.cyl(1.5,1.6,0.22,18),0x5c4033,0,0.11,0);soil.scale.set(1.25,1,0.72);bed.add(soil);
const rim=new THREE.Mesh(new THREE.TorusGeometry(1.52,0.09,8,24),M(0xb9c2cc));rim.rotation.x=Math.PI/2;rim.position.y=0.2;rim.scale.set(1.25,0.72,1);bed.add(rim);
for(let k=0;k<16;k++){const fx=(rng()-0.5)*3.1,fz=(rng()-0.5)*1.5;
bed.add(mesh(G.cyl(0.022,0.022,0.34,5),0x2b8a3e,fx,0.36,fz));
bed.add(mesh(G.sph(0.11,8),[0xff6b6b,0xffd43b,0xf783ac,0xffffff,0xb197fc][k%5],fx,0.57,fz));
bed.add(mesh(G.sph(0.05,6),0xfff3bf,fx,0.63,fz))}
for(let k=0;k<5;k++){const hb=mesh(G.sph(0.34,10),0x2f9e44,-1.5+k*0.75,0.3,(k%2?0.62:-0.62));hb.scale.set(1,0.72,1);bed.add(hb)}
g.add(bed)}
for(let i=0;i<12;i++){const an=rng()*6.283,r=19+rng()*9;const rk=mesh(G.sph(0.35+rng()*0.5,8),0x9aa3ad,Math.cos(an)*r,0.18,Math.sin(an)*r);rk.scale.y=0.62;rk.rotation.y=rng()*3;g.add(rk)}""")

# clouds puffier
rep("""clouds=[];for(let i=0;i<6;i++){const c=new THREE.Group();for(let k=0;k<4;k++){const sp=mesh(G.sph(2+k%2,8),0xffffff,k*2.2,k%2,0);sp.scale.y=0.6;sp.userData.keep=true;c.add(sp)}c.position.set(-60+i*24,28+i%3*4,-30+(i*13)%50);g.add(c);clouds.push(c)}""",
"""clouds=[];for(let i=0;i<7;i++){const c=new THREE.Group();const cm=new THREE.MeshLambertMaterial({color:0xffffff,transparent:true,opacity:0.92});
for(let k=0;k<5;k++){const sp=new THREE.Mesh(G.sph(1.7+((k*7+i)%3)*0.7,12),cm);sp.position.set(k*2.1-4,((k+i)%2)*0.7,((k*3+i)%3-1)*0.9);sp.scale.y=0.58;sp.userData.keep=true;c.add(sp)}
c.position.set(-70+i*23,30+i%3*4.5,-38+(i*13)%56);g.add(c);clouds.push(c)}""")

# ---------- F. applySky: dome + sun arc ----------
rep("""scene.background=inHome?new THREE.Color(0x1b2340):c;scene.fog=inHome?null:new THREE.Fog(c,50,110);
hemi.intensity=inHome?0.95:0.2+0.75*k;sun.intensity=inHome?0.55:0.05+0.75*k;""",
"""scene.background=inHome?new THREE.Color(0x1b2340):c;scene.fog=inHome?null:new THREE.Fog(c,52,125);
skyDome.visible=!inHome;
skyDome.material.uniforms.top.value.set(0x0a1030).lerp(new THREE.Color(0x2f7fc4),clamp(k*1.25,0,1));
skyDome.material.uniforms.mid.value.copy(c);
skyDome.material.uniforms.bot.value.set(0x1a2040).lerp(new THREE.Color(0xeaf7ff),clamp(k*1.3,0,1));
const sa=(h-6)/12*Math.PI;sun.position.set(Math.cos(sa)*38,Math.max(6,Math.sin(sa)*42),16);
sun.color.set(0xff9a4d).lerp(new THREE.Color(0xfff2d8),clamp(k*1.4,0,1));
hemi.color.set(0x8899cc).lerp(new THREE.Color(0xcfe8ff),clamp(k*1.3,0,1));
hemi.groundColor.set(0x2a3048).lerp(new THREE.Color(0x5a7a4a),clamp(k*1.3,0,1));
hemi.intensity=inHome?0.95:0.24+0.72*k;sun.intensity=inHome?0.55:0.04+0.85*k;""")

# ---------- G. home + indoor textures ----------
rep("""function applyHomeColors(){
home.floorMesh.material=M(FLOORS[home.floor%FLOORS.length]);
for(const w of home.wallMeshes)w.material=M(WALLS[home.wall%WALLS.length]);
}""",
"""function applyHomeColors(){
const wt=woodTex();wt.repeat.set(3.5,3.5);
home.floorMesh.material=new THREE.MeshLambertMaterial({color:FLOORS[home.floor%FLOORS.length],map:wt});
home.floorMesh.receiveShadow=true;
const pt2=wallTex();pt2.repeat.set(4,1.2);
for(const w of home.wallMeshes){w.material=new THREE.MeshLambertMaterial({color:WALLS[home.wall%WALLS.length],map:pt2});w.receiveShadow=true}
}""")
rep("""function indoor(fc,wc,neon){
const g=new THREE.Group();g.add(mesh(G.box(16,0.3,16),fc,0,-0.15,0),mesh(G.box(17,0.1,17),0x15182f,0,-0.35,0));
g.add(mesh(G.box(16.4,5,0.4),wc,0,2.5,-8.2),mesh(G.box(0.4,5,16.4),wc,-8.2,2.5,0));""",
"""function indoor(fc,wc,neon){
const g=new THREE.Group();
const fl=mesh(G.box(16,0.3,16),0xffffff,0,-0.15,0);const wt=woodTex();wt.repeat.set(4,4);
fl.material=new THREE.MeshLambertMaterial({color:fc,map:wt});fl.receiveShadow=true;g.add(fl,mesh(G.box(17,0.1,17),0x15182f,0,-0.35,0));
const pt2=wallTex();pt2.repeat.set(4.5,1.4);const wm=new THREE.MeshLambertMaterial({color:wc,map:pt2});
const bw2=mesh(G.box(16.4,5,0.4),0xffffff,0,2.5,-8.2),lw2=mesh(G.box(0.4,5,16.4),0xffffff,-8.2,2.5,0);
bw2.material=wm;lw2.material=wm;bw2.receiveShadow=lw2.receiveShadow=true;g.add(bw2,lw2);
g.add(mesh(G.box(16.4,0.22,0.46),0x3a2c20,0,0.11,-8.18),mesh(G.box(0.46,0.22,16.4),0x3a2c20,-8.18,0.11,0));""")

# home window frame/curtains
rep("g.add(mesh(G.box(3,2,0.1),0x74c0fc,-3,2.4,-6.97,0x112244),mesh(G.box(3.2,0.15,0.2),0xf8f9fa,-3,1.35,-6.9));",
"""g.add(mesh(G.box(3,2,0.1),0x9fd8ff,-3,2.4,-6.97,0x2a5a8a),mesh(G.box(3.3,0.16,0.24),0xf8f9fa,-3,1.34,-6.9),mesh(G.box(3.3,0.16,0.2),0xf8f9fa,-3,3.46,-6.93));
g.add(mesh(G.box(0.1,2,0.12),0xf8f9fa,-3,2.4,-6.94),mesh(G.box(3,0.1,0.12),0xf8f9fa,-3,2.4,-6.94));
g.add(mesh(G.box(0.55,2.3,0.14),0xe64980,-4.75,2.4,-6.9),mesh(G.box(0.55,2.3,0.14),0xe64980,-1.25,2.4,-6.9),mesh(G.cyl(0.035,0.035,4.1,8),0xffd43b,-3,3.62,-6.88).rotateZ(Math.PI/2));
g.add(mesh(G.sph(0.34,12),0xfff3bf,-3.9,2.95,-6.9,0xaa8800),mesh(G.sph(0.5,10),0xffffff,-2.1,2.0,-6.9));""")

p.write_text(s)
print('patched ok, bytes', len(s))
