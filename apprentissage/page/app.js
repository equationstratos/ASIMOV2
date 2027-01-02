import*as T from"three";import{Robot,prepare,cerveau,pose,obstacles}from"./robot.js";import{LD,RC,CL,NC,point}from"./piste.js";
const $=i=>document.getElementById(i),P=$("chp"),pr=x=>P.value=x;
async function lire(u,a,b){const r=await fetch(u);if(!r.ok)throw Error(u);const n=[],R=r.body.getReader();let k=0;for(;;){const{done,value}=await R.read();if(done)break;n.push(value);k+=value.length;pr(a+(b-a)*(1-Math.exp(-k/4e6)))}pr(b);return new Uint8Array(await new Blob(n).arrayBuffer())}
const js=async(u,a,b)=>JSON.parse(new TextDecoder().decode(await lire(u,a,b)));
try{
const[gens,corps,rob]=[await js("generations.json",0,.2),await js("corps.json",.2,.5),await js("robot.xml.json",.5,.5)];
$("cht").textContent="Chargement du moteur physique";
const wasm=await lire("mujoco.wasm",.5,.95),charge=(await import("./mujoco.js")).default,mj=await charge({wasmBinary:wasm});
const noms=prepare(mj,rob.xml);for(const g of gens.liste)g.c=cerveau(g);
// scène
const rd=new T.WebGLRenderer({canvas:$("c"),antialias:true});rd.setPixelRatio(Math.min(devicePixelRatio,1.6));rd.shadowMap.enabled=true;rd.toneMapping=T.ACESFilmicToneMapping;rd.toneMappingExposure=1.15;
const sc=new T.Scene,ciel=new T.Color("#9fc3de");sc.background=ciel;sc.fog=new T.Fog(ciel,30,130);const cam=new T.PerspectiveCamera(42,1,.1,260);cam.up.set(0,0,1);
sc.add(new T.HemisphereLight("#eaf4ff","#4a5a6c",2.2));const so=new T.DirectionalLight("#fff",3);so.castShadow=true;so.shadow.mapSize.set(1024,1024);Object.assign(so.shadow.camera,{left:-7,right:7,top:7,bottom:-7,near:1,far:30});so.shadow.bias=-.0005;sc.add(so,so.target);
// piste d'athlétisme : tartan, pelouse, lignes des couloirs
const A0=Math.PI/2,R0=RC,R1=RC+CL*NC,LI=.05;
function anneau(a,b,z,mat,pas=64){const P=[],U=[],I=[],pt=[];for(let i=0;i<=40;i++)pt.push([0,i/40]);for(let i=1;i<=pas;i++)pt.push([1,i/pas]);for(let i=1;i<=40;i++)pt.push([2,i/40]);for(let i=1;i<=pas;i++)pt.push([3,i/pas]);
  let u=0,px,py;pt.forEach(([k,t],i)=>{for(const r of[a,b]){const L=k%2?Math.PI*r:LD,d=(k>0?LD:0)+(k>1?Math.PI*r:0)+(k>2?LD:0)+t*L-1e-6*(i===pt.length-1),p=point(d,r);if(r===a){if(i)u+=Math.hypot(p[0]-px,p[1]-py);px=p[0];py=p[1]}P.push(p[0],p[1],z);U.push(u/4,r/4)}if(i){const q=2*i;I.push(q-2,q-1,q,q-1,q+1,q)}});
  const g=new T.BufferGeometry;g.setAttribute("position",new T.Float32BufferAttribute(P,3));g.setAttribute("uv",new T.Float32BufferAttribute(U,2));g.setAttribute("normal",new T.Float32BufferAttribute(P.map((_,i)=>i%3===2?1:0),3));g.setIndex(I);const m=new T.Mesh(g,mat);m.receiveShadow=true;sc.add(m);return m}
function grain(base,tons,n,t){const c=document.createElement("canvas");c.width=c.height=256;const g=c.getContext("2d");g.fillStyle=base;g.fillRect(0,0,256,256);for(let i=0;i<n;i++){g.fillStyle=tons[i%tons.length];g.fillRect(Math.random()*256,Math.random()*256,t+Math.random()*t,t+Math.random()*t)}const x=new T.CanvasTexture(c);x.wrapS=x.wrapT=T.RepeatWrapping;x.colorSpace=T.SRGBColorSpace;x.anisotropy=8;return x}
const BL=new T.MeshStandardMaterial({color:"#f4f1ea",roughness:.8,side:T.DoubleSide}),tart=new T.MeshStandardMaterial({map:grain("#a8432f",["#9a3a28","#b65039","#8f3424","#bd5a42"],5200,1.6),roughness:.95,side:T.DoubleSide});
{const t=grain("#47753f",["#3f6b38","#4f7f45","#386333"],3800,2);t.repeat.set(70,70);const h=new T.Mesh(new T.PlaneGeometry(420,420),new T.MeshStandardMaterial({map:t,roughness:1}));h.position.z=-.012;h.receiveShadow=true;sc.add(h);
 const tonte=new T.MeshStandardMaterial({color:"#2f6a2c",transparent:true,opacity:.28,roughness:1});for(let i=-5;i<5;i+=2){const b=new T.Mesh(new T.PlaneGeometry(66,LD/10),tonte);b.position.set(0,(i+.5)*LD/10,-.008);sc.add(b)}}
anneau(R0-.35,R1+.9,0,tart);for(let i=0;i<=NC;i++)anneau(R0+CL*i,R0+CL*i+LI,.004,BL,96);{const b=anneau(R0-.02,R0+.03,.05,BL,96);b.castShadow=true}
// repères de distance, numéros de couloir, ligne d'arrivée
function texte(s,h,c="#fff"){const k=document.createElement("canvas");k.width=256;k.height=96;const g=k.getContext("2d");g.font="800 78px Archivo,sans-serif";g.fillStyle=c;g.textAlign="center";g.fillText(s,128,76);const t=new T.CanvasTexture(k);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return new T.Mesh(new T.PlaneGeometry(h*2.67,h),new T.MeshBasicMaterial({map:t,transparent:true,depthWrite:false}))}
{const lg=(d,w,a,b)=>{const q=point(d,R0),m=new T.Mesh(new T.PlaneGeometry(b-a,w),BL);const k=(a+b)/2-R0,p=point(d*(1),R0,-k);m.position.set(p[0],p[1],.006);m.rotation.z=q[2];sc.add(m)};
 lg(0,.07,R0,R1);for(let m=10;m<400;m+=10){lg(m,.05,R1+.05,R1+.45)}for(let m=10;m<400;m+=10){const p=point(m,R0,-(CL*NC+1.6)),t=texte(m+" m",.62);t.position.set(p[0],p[1],.01);t.rotation.z=p[2];sc.add(t)}
 for(let c=1;c<=NC;c++)for(const s of[.9,LD+Math.PI*R0+.9]){const p=point(s,R0,-CL*(c-.5)),t=texte(String(c),.8);t.position.set(p[0],p[1],.008);t.rotation.z=p[2];sc.add(t)}}
// obstacles dessinés aux mêmes dimensions que dans la physique
const GO=new T.Group;sc.add(GO);const mo={h:new T.MeshStandardMaterial({color:"#f7f7f4",roughness:.5}),n:new T.MeshStandardMaterial({color:"#1b2733",roughness:.6}),m:new T.MeshStandardMaterial({color:"#2f6fb0",roughness:.75}),p:new T.MeshStandardMaterial({color:"#e9e4da",roughness:.8})},boite=new T.BoxGeometry(1,1,1);
function dessine(type){GO.clear();const O=obstacles(),L=[];for(const[a,b,h]of O)for(const q of[0,LD+Math.PI*R0])for(let c=1;c<=NC;c++)L.push([q+(a+b)/2,b-a,h,c]);if(!L.length)return;const m4=new T.Matrix4;
  const lot=(mat,f)=>{const m=new T.InstancedMesh(boite,mat,L.length);L.forEach((o,i)=>{const[s,l,h,c]=o,[w,lo,ha,z,ds=0]=f(l,h),p=point(s+ds,R0,-CL*(c-.5)-.025);m4.makeScale(w,lo,ha);m4.setPosition(p[0],p[1],z);m.setMatrixAt(i,m4)});m.castShadow=m.receiveShadow=true;m.frustumCulled=false;GO.add(m)};
  if(type==="haies"){lot(mo.h,(l,h)=>[CL-.1,l,h,h/2]);lot(mo.n,(l,h)=>[.34,l+.004,h*.5,h*.72])}else if(type==="marches"){lot(mo.m,(l,h)=>[CL-.06,l,h,h/2]);lot(mo.h,(l,h)=>[CL-.06,.09,.05,h-.022,-l/2+.043]);lot(mo.h,(l,h)=>[CL-.06,.09,.05,h-.022,l/2-.043])}else lot(mo.p,(l,h)=>[CL-.06,l,h,h/2])}
// corps du robot, une instance par robot
const bin=Uint8Array.from(atob(corps.bin),c=>c.charCodeAt(0)),NM=12;const mat=new T.MeshStandardMaterial({vertexColors:true,flatShading:true,roughness:.42,metalness:.25}),mg=new T.MeshBasicMaterial({vertexColors:true});
const PC=corps.pieces.map(p=>{const q=new Int16Array(bin.slice(p.o,p.o+18*p.n).buffer),c=bin.subarray(p.o+18*p.n,p.o+22*p.n),ps=new Float32Array(9*p.n),cl=new Float32Array(9*p.n),co=new T.Color;
  for(let i=0;i<9*p.n;i++)ps[i]=q[i]/20000;for(let i=0;i<p.n;i++){co.setRGB(c[4*i]/255,c[4*i+1]/255,c[4*i+2]/255,T.SRGBColorSpace);const k=c[4*i+3]?1.8:1;for(let v=0;v<3;v++){cl[9*i+3*v]=co.r*k;cl[9*i+3*v+1]=co.g*k;cl[9*i+3*v+2]=co.b*k}}
  const g=new T.BufferGeometry;g.setAttribute("position",new T.BufferAttribute(ps,3));g.setAttribute("color",new T.BufferAttribute(cl,3));const m=new T.InstancedMesh(g,mat,NM);m.castShadow=true;m.frustumCulled=false;m.count=0;sc.add(m);return{m,i:noms.indexOf(p.b)}});
// scénarios
const S=gens.scenes;let sce,R=[],tps=0,lent=false,pause=false,suivi=0,essai=1,vue=0,et=[],ob="aucun",capv=0;const HO={haies:[.1,.25,.2],marches:[.04,.10,.08],planches:[.03,.06,.04]};
let hok="";const haut=()=>{const r=(sce?.hauteurs||HO)[ob],k=ob+r;if(r&&k!==hok){$("h").min=r[0];$("h").max=r[1];$("h").value=r[2]}hok=k};
$("modes").innerHTML="";S.forEach((s,i)=>{const b=document.createElement("button");b.textContent=s.nom;b.onclick=()=>choisir(i);$("modes").append(b)});
[...$("obs").children].forEach(b=>b.onclick=()=>{ob=b.dataset.o;sce.neuf=1;choisir(S.indexOf(sce))});$("h").oninput=()=>{$("ho").textContent=Math.round($("h").value*100)+" cm"};$("h").onchange=()=>choisir(S.indexOf(sce),true);
function choisir(i,garde){const v0=sce===S[i]&&!S[i].neuf?+$("v").value:0;sce=S[i];sce.neuf=0;haut();[...$("modes").children].forEach((b,k)=>b.setAttribute("aria-pressed",k===i));[...$("obs").children].forEach(b=>b.setAttribute("aria-pressed",b.dataset.o===ob));
  R.forEach(r=>r.d.delete());R=[];$("lh").hidden=ob==="aucun";$("h").oninput();pose(ob,+$("h").value);dessine(ob);const li=ob!=="aucun"&&sce.robotsObs||sce.robots,n=li.length,c0=Math.max(1,Math.min(NC+1-n,Math.round(4.5-(n-1)/2)));essai=1;suivi=0;
  const vm=ob!=="aucun"&&sce.vmaxObs||sce.vmax;$("v").min=ob!=="aucun"&&sce.vminObs||sce.vmin;$("v").max=vm;$("v").value=v0||(ob!=="aucun"&&sce.vObs||sce.v);
  R=li.map((g,k)=>{const r=new Robot(gens.liste[g].c,c0+k);r.nom=sce.chocs?String(k+1):gens.liste[g].nom;return r});vit();$("et").innerHTML="";et=R.map(()=>{const d=document.createElement("div");$("et").append(d);return d});$("note").textContent=ob!=="aucun"&&sce.noteObs||sce.note;if(!garde){vue=0;
  orb.d=sce.d??(n>1?4:3.9);orb.a=sce.a??(n>1?.06:.95);orb.h=n>1?.42:.2;orb.z=1}tps=0;capv=0}
function vit(){const v=+$("v").value;$("vo").textContent=v.toFixed(2).replace(".",",")+" m/s";R.forEach(r=>r.v=v)}
const orb={d:6,a:.5,h:.3},zoom=k=>{orb.d=Math.min(20,Math.max(1.8,orb.d*k));orb.z=Math.min(3,Math.max(.25,(orb.z??1)*k))};
$("v").oninput=vit;$("ral").onclick=()=>{lent=!lent;$("ral").setAttribute("aria-pressed",lent)};
$("push").onclick=()=>{const s=Math.random()<.5?-1:1;R.forEach(r=>{const f=s*(sce.force??100);r.push=[f*Math.cos(r.cap),f*Math.sin(r.cap),5]})};
$("re").onclick=()=>{R.forEach(r=>r.zero());tps=0;essai=1};
$("cam").onclick=()=>{vue=(vue+1)%(R[0]?.cam0?4:3);if(vue<3)[orb.a,orb.h]=[[.95,.2],[Math.PI/2,.06],[0,.12]][vue]};
// ce que voit la caméra de tête : image de profondeur (clair = proche), traits = obstacles reconnus
const oe=$("oe"),ox=oe.getContext("2d"),OW=80,OH=48,oi=ox.createImageData(OW,OH),TI=35*Math.PI/180,TV=Math.tan(29*Math.PI/180),TH_=Math.tan(43.5*Math.PI/180),NOMS={hanche:"hanche",roulis_h:"hanche",rot_h:"hanche",genou:"genou",cheville:"cheville",roulis_c:"cheville",taille:"taille",epaule:"épaule"};
function oeil(r){const c=r.cam0;if(!c)return;const M=r.d.xmat,H=9*noms.indexOf("tete"),demi=r.T/2,sl=r.sp%demi,tx=Math.sin(r.cap),ty=-Math.cos(r.cap),q=r.d.qpos,s0=sl+(c[0]-q[0])*tx+(c[1]-q[1])*ty,ob=sl<LD?obstacles().filter(o=>o[1]>s0&&o[0]<s0+9):[],ci=Math.cos(TI),si=Math.sin(TI),D=oi.data;
  const ax=[0,-ci,-si],up=[0,-si,ci],m=v=>[0,1,2].map(i=>M[H+3*i]*v[0]+M[H+3*i+1]*v[1]+M[H+3*i+2]*v[2]),A=m(ax),U=m(up),X=m([1,0,0]);
  for(let y=0;y<OH;y++)for(let x=0;x<OW;x++){const u=(1-(2*x+1)/OW)*-TH_,v=(1-(2*y+1)/OH)*TV,a=A[0]-X[0]*u+U[0]*v,b=A[1]-X[1]*u+U[1]*v,dz=A[2]-X[2]*u+U[2]*v,ds=a*tx+b*ty;let t=dz<-1e-3?-c[2]/dz:99;
    for(const[p,f,h]of ob){if(ds>1e-3){const t1=(p-s0)/ds;if(t1>0&&t1<t){const z=c[2]+t1*dz;if(z>=0&&z<=h)t=t1}}if(dz<-1e-3){const t2=(h-c[2])/dz;if(t2<t){const w=s0+t2*ds;if(w>=p&&w<=f)t=t2}}}
    const i=4*(y*OW+x);t+=.0036*t*t*(Math.random()-.5)*3;const k=t>9||Math.random()<.02?0:Math.max(.08,1-(t-.8)/5.2);D[i]=20+150*k*k;D[i+1]=34+200*k;D[i+2]=58+190*k;D[i+3]=255}
  ox.putImageData(oi,0,0);ox.fillStyle="#ffb02e";for(const[a,,h]of r.vu){const f=r.s+a-(r.s+(s0-sl)),z=h-c[2],hx=f*tx,hy=f*ty,d=hx*A[0]+hy*A[1]+z*A[2],e=(hx*U[0]+hy*U[1]+z*U[2])/d/TV;if(d>.3&&Math.abs(e)<1)ox.fillRect(0,Math.round((1-e)/2*OH)-1,OW,2)}
  const o=r.vu.find(o=>o[0]>0),cm=Math.round(100*(o?.[2]??0));$("oet").textContent=o?`obstacle à ${o[0].toFixed(1).replace(".",",")} m, ${cm} cm de haut`:"voie libre";
  const ch=Math.min(1,r.chaud);$("chb").style.width=100*ch+"%";$("chb").className=ch>.85?"c":"";$("cht2").textContent=ch>.85?`${NOMS[r.mot]} chaude : il ralentit`.replace("genou chaude","genou chaud"):`chauffe moteurs ${Math.round(100*ch)} %`}
// doigts et souris
const pt=new Map;let ec=0;const C=$("c");C.onpointerdown=e=>{pt.set(e.pointerId,[e.clientX,e.clientY]);C.setPointerCapture(e.pointerId)};C.onpointerup=C.onpointercancel=e=>{pt.delete(e.pointerId);ec=0};
C.onpointermove=e=>{const p=pt.get(e.pointerId);if(!p)return;if(pt.size===1){orb.a-=(e.clientX-p[0])*.006;orb.h=Math.min(1.45,Math.max(.02,orb.h+(e.clientY-p[1])*.005))}pt.set(e.pointerId,[e.clientX,e.clientY]);if(pt.size===2){const[a,b]=[...pt.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(ec)zoom(ec/d);ec=d}};
C.onwheel=e=>{zoom(Math.exp(e.deltaY*.001))};
const m4=new T.Matrix4,cib=new T.Vector3(0,0,.85),pj=new T.Vector3;let nim=0,av=performance.now(),acc=0,rat=1,cpu=0;
choisir(0);$("ch").remove();
function img(t){requestAnimationFrame(img);const dt=Math.min(.1,(t-av)/1000);av=t;acc+=dt*(lent?.25:1);const t0=performance.now();let n=0;
  while(acc>=.02&&performance.now()-t0<24){for(const r of R){if(sce.chocs&&!r.ko&&r.t>(r.pc??=2+2*Math.random())){const a=6.283*Math.random();r.push=[sce.chocs*Math.cos(a),sce.chocs*Math.sin(a),5];r.pc=r.t+1.5+2*Math.random()}r.pas()}acc-=.02;tps+=.02;n++}
  if(acc>.06)acc=.02;rat+=((n*.02)/(Math.max(dt,.001)*(lent?.25:1))-rat)*.03;
  if(sce.duree&&tps>sce.duree||R.every(r=>r.ko&&r.t-r.ko>1.6)){R.forEach(r=>{r.zero();r.pc=undefined});tps=0;essai++}
  // affichage
  let ly=0,k=0;R.forEach((r,i)=>{const p=r.d.xpos,M=r.d.xmat;for(const q of PC){const a=3*q.i,b=9*q.i;m4.set(M[b],M[b+1],M[b+2],p[a],M[b+3],M[b+4],M[b+5],p[a+1],M[b+6],M[b+7],M[b+8],p[a+2],0,0,0,1);q.m.setMatrixAt(i,m4)}if(!r.ko||R.length===1){k++}});
  for(const q of PC){q.m.count=R.length;q.m.instanceMatrix.needsUpdate=true}
  const ds=R.map(r=>r.dist),viv=ds.filter((_,i)=>!R[i].ko),av1=viv.length?Math.max(...viv):Math.max(...ds),ar1=Math.min(...ds.map(d=>Math.max(d,-.5))),un=R.length===1;
  const li=k=>1-Math.exp(-dt*k),me=R[un?0:ds.indexOf(av1)]??R[0],p0=un?[R[0].d.qpos[0],R[0].d.qpos[1],R[0].cap]:point(av1*.6+ar1*.4,RC+CL*NC/2+(R.reduce((a,r)=>a+r.c,0)/R.length-4.5)*CL);{let e=p0[2]-capv;e-=2*Math.PI*Math.round(e/2/Math.PI);capv+=e*li(3)}
  if(Math.hypot(p0[0]-cib.x,p0[1]-cib.y)>9){cib.x=p0[0];cib.y=p0[1]}cib.x+=(p0[0]-cib.x)*li(un?16:5);cib.y+=(p0[1]-cib.y)*li(un?20:5);const W=innerWidth,H=innerHeight,F=W<800?$("pied").offsetHeight:0,as=W/(H-F),larg=un?0:(R.length*1.22+.2+(av1-ar1)*.75)/Math.min(1.5,W/(H-F*.6))/.78,D=Math.max(orb.d*(as<1?1.25:1),larg*(orb.z??1));cam.position.set(cib.x+D*Math.cos(orb.h)*Math.sin(orb.a+capv),cib.y-D*Math.cos(orb.h)*Math.cos(orb.a+capv),Math.max(.12,D*Math.sin(orb.h)+.75));cam.lookAt(cib.x,cib.y,.86);
  cam.setViewOffset(W,H,0,F/2-(W<800?20:0),W,H);
  so.position.set(cib.x+3,cib.y-3,9);so.target.position.set(cib.x,cib.y,0);
  if(rd.domElement.width!==Math.floor(W*rd.getPixelRatio())||H!==img.h){img.h=H;rd.setSize(W,H,false);cam.aspect=W/H;cam.updateProjectionMatrix()}
  {const ok=!!me.cam0;$("oeb").hidden=!ok;if(ok&&!(nim++%3))oeil(me);if(vue===3&&ok){const c=me.cam0,M=me.d.xmat,H=9*noms.indexOf("tete"),g=(x,y,z)=>[0,1,2].map(i=>M[H+3*i]*x+M[H+3*i+1]*y+M[H+3*i+2]*z),a=g(0,-Math.cos(TI*.4),-Math.sin(TI*.4)),f=g(0,-.03,0);cam.position.set(c[0]+f[0],c[1]+f[1],c[2]+f[2]);cam.lookAt(c[0]+a[0],c[1]+a[1],c[2]+a[2])}if(cam.fov!==(vue===3?84:42)){cam.fov=vue===3?84:42;cam.updateProjectionMatrix()}}
  rd.render(sc,cam);
  const nt=noms.indexOf("tete"),pl=[];R.forEach((r,i)=>{const p=r.d.xpos,e=et[i];if(R.length===1){e.style.display="none";return}
    pj.set(p[3*nt],p[3*nt+1],p[3*nt+2]+.28).project(cam);let x=(pj.x+1)/2*W,y=(1-pj.y)/2*H;e.className=r.ko?"ko":"";e.textContent="";e.append(r.nom,document.createElement("br"),(r.ko?"tombé à ":"")+Math.max(0,r.dist).toFixed(1).replace(".",",")+" m");
    const l=e.offsetWidth/2+4;x=Math.min(W-l,Math.max(l,x));for(let k=0;k<6;k++){const c=pl.find(q=>Math.abs(q.x-x)<q.l+l&&Math.abs(q.y-y)<32);if(!c)break;y=c.y-33}pl.push({x,y,l});e.style.transform=`translate(${x}px,${y}px) translate(-50%,-100%)`});
  const r0=R[0];$("chrono").textContent=R.length>1?tps.toFixed(1).replace(".",",")+" s":Math.max(0,r0.vm).toFixed(1).replace(".",",")+" m/s";const sm=document.createElement("small");sm.textContent=(R.length>1?"essai "+essai+(sce.chocs?", "+R.filter(r=>!r.ko).length+" debout sur "+R.length:""):(r0.ko?"tombé":Math.max(0,r0.dist).toFixed(0)+" m"+(sce.course?", vol "+Math.round(100*r0.air)+" %":" parcourus")))+(rat<.9&&!lent?", ralenti ×"+rat.toFixed(1).replace(".",","):"");$("chrono").append(sm)}
requestAnimationFrame(img);window.__R=()=>R;
}catch(e){$("ch")?.replaceChildren(Object.assign(document.createElement("b"),{textContent:"La simulation n'a pas pu démarrer sur cet appareil."}),Object.assign(document.createElement("span"),{textContent:String(e.message||e).slice(0,160)}));console.error(e)}
