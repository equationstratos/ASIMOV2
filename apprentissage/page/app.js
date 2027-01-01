import*as T from"three";import{Robot,prepare,cerveau}from"./robot.js";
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
const sc=new T.Scene,ciel=new T.Color("#6d8fae");sc.background=ciel;sc.fog=new T.Fog(ciel,14,42);const cam=new T.PerspectiveCamera(42,1,.1,120);cam.up.set(0,0,1);
sc.add(new T.HemisphereLight("#eaf4ff","#4a5a6c",2.2));const so=new T.DirectionalLight("#fff",3);so.castShadow=true;so.shadow.mapSize.set(1024,1024);Object.assign(so.shadow.camera,{left:-7,right:7,top:7,bottom:-7,near:1,far:30});so.shadow.bias=-.0005;sc.add(so,so.target);
const dm=document.createElement("canvas");dm.width=dm.height=256;{const g=dm.getContext("2d");g.fillStyle="#3c5f80";g.fillRect(0,0,256,256);g.fillStyle="#2c4a67";g.fillRect(0,0,128,128);g.fillRect(128,128,128,128);g.strokeStyle="#7d9db8";g.lineWidth=2;g.strokeRect(0,0,128,128);g.strokeRect(128,128,128,128)}
const tx=new T.CanvasTexture(dm);tx.wrapS=tx.wrapT=T.RepeatWrapping;tx.repeat.set(100,100);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;const sol=new T.Mesh(new T.PlaneGeometry(200,200),new T.MeshStandardMaterial({map:tx,roughness:.7,metalness:.1}));sol.receiveShadow=true;sc.add(sol);
// repères de distance
function texte(s,h){const c=document.createElement("canvas");c.width=256;c.height=96;const g=c.getContext("2d");g.font="800 72px Archivo,sans-serif";g.fillStyle="#fff";g.textAlign="center";g.fillText(s,128,74);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return new T.Mesh(new T.PlaneGeometry(h*2.67,h),new T.MeshBasicMaterial({map:t,transparent:true}))}
const MAT=new T.MeshBasicMaterial({color:"#fff"}),lig=new T.Group;sc.add(lig);
function pistes(w){lig.clear();for(let m=0;m<=60;m+=m<20?2:5){const l=new T.Mesh(new T.PlaneGeometry(w,m?.025:.07),MAT);l.position.set(0,-m,.002);lig.add(l);const t=texte(m+" m",.34);t.position.set(-w/2-.5,-m,.004);t.rotation.z=0;lig.add(t)}}
// corps du robot, une instance par robot
const bin=Uint8Array.from(atob(corps.bin),c=>c.charCodeAt(0)),NM=12;const mat=new T.MeshStandardMaterial({vertexColors:true,flatShading:true,roughness:.42,metalness:.25}),mg=new T.MeshBasicMaterial({vertexColors:true});
const PC=corps.pieces.map(p=>{const q=new Int16Array(bin.slice(p.o,p.o+18*p.n).buffer),c=bin.subarray(p.o+18*p.n,p.o+22*p.n),ps=new Float32Array(9*p.n),cl=new Float32Array(9*p.n),co=new T.Color;
  for(let i=0;i<9*p.n;i++)ps[i]=q[i]/20000;for(let i=0;i<p.n;i++){co.setRGB(c[4*i]/255,c[4*i+1]/255,c[4*i+2]/255,T.SRGBColorSpace);const k=c[4*i+3]?1.8:1;for(let v=0;v<3;v++){cl[9*i+3*v]=co.r*k;cl[9*i+3*v+1]=co.g*k;cl[9*i+3*v+2]=co.b*k}}
  const g=new T.BufferGeometry;g.setAttribute("position",new T.BufferAttribute(ps,3));g.setAttribute("color",new T.BufferAttribute(cl,3));const m=new T.InstancedMesh(g,mat,NM);m.castShadow=true;m.frustumCulled=false;m.count=0;sc.add(m);return{m,i:noms.indexOf(p.b)}});
// scénarios
const S=gens.scenes;let sce,R=[],tps=0,lent=false,pause=false,suivi=0,essai=1,vue=0,et=[];
$("modes").innerHTML="";S.forEach((s,i)=>{const b=document.createElement("button");b.textContent=s.nom;b.onclick=()=>choisir(i);$("modes").append(b)});
function choisir(i){sce=S[i];[...$("modes").children].forEach((b,k)=>b.setAttribute("aria-pressed",k===i));R.forEach(r=>r.d.delete());const n=sce.robots.length,e=sce.ecart??.95;essai=1;suivi=0;
  R=sce.robots.map((g,k)=>{const r=new Robot(gens.liste[g].c,(k-(n-1)/2)*-e);r.nom=sce.chocs?String(k+1):gens.liste[g].nom;return r});$("v").min=sce.vmin;$("v").max=sce.vmax;$("v").value=sce.v;vit();pistes(n*e+.4);$("et").innerHTML="";et=R.map(()=>{const d=document.createElement("div");$("et").append(d);return d});$("note").textContent=sce.note;vue=0;
  orb.d=sce.d??(n>1?4:3.9);orb.a=sce.a??(n>1?.06:.95);orb.h=n>1?.42:.2;orb.z=1;tps=0}
function vit(){const v=+$("v").value;$("vo").textContent=v.toFixed(2).replace(".",",")+" m/s";R.forEach(r=>r.v=v)}
const orb={d:6,a:.5,h:.3},zoom=k=>{orb.d=Math.min(20,Math.max(1.8,orb.d*k));orb.z=Math.min(3,Math.max(.25,(orb.z??1)*k))};
$("v").oninput=vit;$("ral").onclick=()=>{lent=!lent;$("ral").setAttribute("aria-pressed",lent)};
$("push").onclick=()=>{const s=Math.random()<.5?-1:1;R.forEach(r=>{r.push=[s*(sce.force??100),0,5];r.pv=r.t})};
$("re").onclick=()=>{R.forEach(r=>r.zero());tps=0;essai=1};
$("cam").onclick=()=>{vue=(vue+1)%3;[orb.a,orb.h]=[[.95,.2],[Math.PI/2,.06],[0,.12]][vue]};
// doigts et souris
const pt=new Map;let ec=0;const C=$("c");C.onpointerdown=e=>{pt.set(e.pointerId,[e.clientX,e.clientY]);C.setPointerCapture(e.pointerId)};C.onpointerup=C.onpointercancel=e=>{pt.delete(e.pointerId);ec=0};
C.onpointermove=e=>{const p=pt.get(e.pointerId);if(!p)return;if(pt.size===1){orb.a-=(e.clientX-p[0])*.006;orb.h=Math.min(1.45,Math.max(.02,orb.h+(e.clientY-p[1])*.005))}pt.set(e.pointerId,[e.clientX,e.clientY]);if(pt.size===2){const[a,b]=[...pt.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(ec)zoom(ec/d);ec=d}};
C.onwheel=e=>{zoom(Math.exp(e.deltaY*.001))};
const m4=new T.Matrix4,cib=new T.Vector3(0,0,.85),pj=new T.Vector3;let av=performance.now(),acc=0,rat=1,cpu=0;
choisir(0);$("ch").remove();
function img(t){requestAnimationFrame(img);const dt=Math.min(.1,(t-av)/1000);av=t;acc+=dt*(lent?.25:1);const t0=performance.now();let n=0;
  while(acc>=.02&&performance.now()-t0<24){for(const r of R){if(sce.chocs&&!r.ko&&r.t>(r.pc??=2+2*Math.random())){const a=6.283*Math.random();r.push=[sce.chocs*Math.cos(a),sce.chocs*Math.sin(a),5];r.pc=r.t+1.5+2*Math.random()}r.pas()}acc-=.02;tps+=.02;n++}
  if(acc>.06)acc=.02;rat+=((n*.02)/(Math.max(dt,.001)*(lent?.25:1))-rat)*.03;
  if(sce.duree&&tps>sce.duree||R.every(r=>r.ko&&r.t-r.ko>1.6)){R.forEach(r=>{r.zero();r.pc=undefined});tps=0;essai++}
  // affichage
  let ly=0,k=0;R.forEach((r,i)=>{const p=r.d.xpos,M=r.d.xmat;for(const q of PC){const a=3*q.i,b=9*q.i;m4.set(M[b],M[b+1],M[b+2],p[a],M[b+3],M[b+4],M[b+5],p[a+1],M[b+6],M[b+7],M[b+8],p[a+2],0,0,0,1);q.m.setMatrixAt(i,m4)}if(!r.ko||R.length===1){ly+=r.d.qpos[1];k++}});
  for(const q of PC){q.m.count=R.length;q.m.instanceMatrix.needsUpdate=true}
  const ds=R.map(r=>r.dist),viv=ds.filter((_,i)=>!R[i].ko),av1=viv.length?Math.max(...viv):Math.max(...ds),ar1=Math.min(...ds.map(d=>Math.max(d,-.5))),un=R.length===1;
  const cy=un?R[0].d.qpos[1]:-(av1*.6+ar1*.4),cx=un?R[0].d.qpos[0]:0;const li=k=>1-Math.exp(-dt*k);cib.x+=(cx-cib.x)*li(8);cib.y+=(cy-cib.y)*li(un?20:4);
  const W=innerWidth,H=innerHeight,F=W<800?$("pied").offsetHeight:0,as=W/(H-F),larg=un?0:(R.length*.95+1.5+(av1-ar1)*.75)/Math.min(1.5,as)/.78,D=Math.max(orb.d*(as<1?1.1:1),larg*(orb.z??1));cam.position.set(cib.x+D*Math.cos(orb.h)*Math.sin(orb.a),cib.y-D*Math.cos(orb.h)*Math.cos(orb.a),Math.max(.12,D*Math.sin(orb.h)+.75));sc.fog.near=D+6;sc.fog.far=D+38;cam.lookAt(cib.x,cib.y,.86);
  cam.setViewOffset(W,H,0,F/2-(W<800?20:0),W,H);
  so.position.set(cib.x+3,cib.y-3,9);so.target.position.set(cib.x,cib.y,0);
  if(rd.domElement.width!==Math.floor(W*rd.getPixelRatio())||H!==img.h){img.h=H;rd.setSize(W,H,false);cam.aspect=W/H;cam.updateProjectionMatrix()}
  rd.render(sc,cam);
  const nt=noms.indexOf("tete"),pl=[];R.forEach((r,i)=>{const p=r.d.xpos,e=et[i];if(R.length===1){e.style.display="none";return}
    pj.set(p[3*nt],p[3*nt+1],p[3*nt+2]+.28).project(cam);let x=(pj.x+1)/2*W,y=(1-pj.y)/2*H;e.className=r.ko?"ko":"";e.textContent="";e.append(r.nom,document.createElement("br"),(r.ko?"tombé à ":"")+Math.max(0,r.dist).toFixed(1).replace(".",",")+" m");
    const l=e.offsetWidth/2+4;x=Math.min(W-l,Math.max(l,x));for(let k=0;k<6;k++){const c=pl.find(q=>Math.abs(q.x-x)<q.l+l&&Math.abs(q.y-y)<32);if(!c)break;y=c.y-33}pl.push({x,y,l});e.style.transform=`translate(${x}px,${y}px) translate(-50%,-100%)`});
  const r0=R[0];$("chrono").textContent=R.length>1?tps.toFixed(1).replace(".",",")+" s":Math.max(0,r0.vm).toFixed(1).replace(".",",")+" m/s";const sm=document.createElement("small");sm.textContent=(R.length>1?"essai "+essai+(sce.chocs?", "+R.filter(r=>!r.ko).length+" debout sur "+R.length:""):(r0.ko?"tombé":r0.dist.toFixed(0)+" m"+(sce.course?", vol "+Math.round(100*r0.air)+" %":" parcourus")))+(rat<.9&&!lent?", ralenti ×"+rat.toFixed(1).replace(".",","):"");$("chrono").append(sm)}
requestAnimationFrame(img);window.__R=()=>R;
}catch(e){$("ch")?.replaceChildren(Object.assign(document.createElement("b"),{textContent:"La simulation n'a pas pu démarrer sur cet appareil."}),Object.assign(document.createElement("span"),{textContent:String(e.message||e).slice(0,160)}));console.error(e)}
