// Un robot : physique MuJoCo + cerveau appris. Même calcul que l'entraînement (env.cpp), pas de 2 ms, commande à 50 Hz.
import{rayon,tour,point,projette,parcours,xmlObstacles,LD}from"./piste.js";import{Oeil,G}from"./oeil.js";
export const NA=17,NO=73;
const ACT="hanche_g roulis_h_g rot_h_g genou_g cheville_g roulis_c_g hanche_d roulis_h_d rot_h_d genou_d cheville_d roulis_c_d taille epaule_g coude_g epaule_d coude_d".split(" ");
const Q0=[-.25,0,0,.45,-.2,0,-.25,0,0,.45,-.2,0,0,.05,-.2,.05,-.2],SC=[.5,.2,.2,.5,.35,.12,.5,.2,.2,.5,.35,.12,.2,.35,.2,.35,.2];
const MOT={hanche:[250,8,320,15.8],roulis_h:[300,10,320,15.8],rot_h:[150,5,200,17.4],genou:[250,7,200,17.4],cheville:[150,4,240,12.57],roulis_c:[80,1.5,87,34],taille:[200,6,200,17.4],epaule:[80,3,120,12.57],roulis_e:[80,3,75,12.25],rot_b:[60,2,75,12.25],coude:[60,2,75,12.25]};
// couple tenable en continu (fiches ENCOS) ; durée de chauffe de 60 s : estimation, non publiée
const CONT={hanche:72,roulis_h:72,rot_h:44,genou:44,cheville:80,roulis_c:29,taille:44,epaule:40},TCH=60;
const swp=[6,7,8,9,10,11,0,1,2,3,4,5,12,15,16,13,14],sg=i=>i===12?-1:1;
const PO=[],SO=[];for(let i=0;i<15;i++){PO.push(i);SO.push([1,-1,1,-1,1,-1,1,-1,1,1,1,1,-1,-1,-1][i])}for(let k=0;k<3;k++)for(let i=0;i<17;i++){PO.push(15+17*k+swp[i]);SO.push(sg(i))}for(let i=66;i<73;i++){PO.push(i);SO.push(i===66?-1:1)}
const clamp=(x,a,b)=>x<a?a:x>b?b:x;
function f16(u){const s=u&0x8000?-1:1,e=(u>>10)&31,f=u&1023;return e?s*2**(e-15)*(1+f/1024):s*2**-14*(f/1024)}
export function cerveau(j){const b=Uint8Array.from(atob(j.w),c=>c.charCodeAt(0)),h=new Uint16Array(b.buffer),W=new Float32Array(h.length);for(let i=0;i<h.length;i++)W[i]=f16(h[i]);
  const N=j.ni??66,S=j.na??17,T=[N,256,128,128,S];let o=2*N;const L=[];for(let k=0;k<4;k++){const a=T[k],b=T[k+1];const w=new Float32Array(a*b);for(let i=0;i<a;i++)for(let m=0;m<b;m++)w[m*a+i]=W[o+i*b+m];o+=a*b;L.push({w,b:W.slice(o,o+b),a,n:b});o+=b}
  const f=x=>{for(let k=0;k<4;k++){const{w,b,a,n}=L[k],y=new Float32Array(n);for(let m=0;m<n;m++){let s=b[m];const r=m*a;for(let i=0;i<a;i++)s+=w[r+i]*x[i];y[m]=k<3?(s>0?s:Math.expm1(s)):s}x=y}return x};
  const mi=i=>i<17?swp[i]:i,ms=i=>i===12?-1:1;
  return{P:j.P,it:j.it,ni:N,f:o=>{const x=new Float32Array(N),y=new Float32Array(N);for(let i=0;i<N;i++){x[i]=clamp((o[i]-W[i])*W[N+i],-8,8);y[i]=clamp((o[PO[i]]*SO[i]-W[i])*W[N+i],-8,8)}const A=f(x),B=f(y),r=new Float32Array(18);for(let i=0;i<S;i++)r[i]=.5*(A[i]+B[mi(i)]*ms(i));return r}}}
let M,model,J,acts,iB,iT,iH,pieds,mid,XML,OB=[];
export const obstacles=()=>OB;
// change les obstacles : nouveau modèle physique (les robots doivent être recréés)
export function pose(type,h){OB=parcours(type,h);const v=model;model=M.MjModel.from_xml_string(XML.replace("</worldbody>",xmlObstacles(OB)+"</worldbody>"));v?.delete()}
const sol=(s,m=0)=>{let g=0;for(const[a,b,h]of OB)if(s>a-m&&s<b+m&&h>g)g=h;return g};
export function prepare(mj,xml){M=mj;XML=xml;model=mj.MjModel.from_xml_string(xml);J=[];acts=[];mid=i=>mj.mj_id2name(model,1,i);iB=-1;
  const noms=[];for(let i=0;i<model.nbody;i++)noms.push(mj.mj_id2name(model,1,i));iB=noms.indexOf("bassin");iT=noms.indexOf("torse");iH=noms.indexOf("tete");pieds=[noms.indexOf("pied_g"),noms.indexOf("pied_d")];
  for(let i=1;i<model.njnt;i++){const s=mj.mj_id2name(model,3,i),b=s.replace(/_[gd]$/,""),a=ACT.indexOf(s);J.push({q:model.jnt_qposadr[i],v:model.jnt_dofadr[i],a,b,m:MOT[b],t:b==="roulis_e"?.15:0,lo:model.jnt_range[2*i],hi:model.jnt_range[2*i+1]});if(a>=0)acts[a]=J.length-1}
  return noms}
export class Robot{
  constructor(pol,c){this.pol=pol;this.reel=pol.P.reel>0;this.ga=Math.max(.3,pol.P.accel??.3);this.oeil=new Oeil;this.vu=[];this.tg=J.map(j=>j.b==="roulis_e"?pol.P.roulis??.15:j.b==="rot_b"?pol.P.rotb??0:j.t);this.c=c;this.r=rayon(c);this.T=tour(c);this.d=new M.MjData(model);this.v=1;this.zero()}
  zero(){const d=this.d,q=d.qpos;M.mj_resetData(model,d);this.Q0=Q0.slice();this.Q0[14]=this.Q0[16]=this.pol.P.coude??-.2;for(const j of J)q[j.q]=j.a>=0?this.Q0[j.a]:this.tg[J.indexOf(j)];const p=point(0,this.r);q[0]=p[0];q[1]=p[1];q[2]=.944;M.mj_forward(model,d);this.a=new Float32Array(18);this.ph=0;this.t=0;this.ko=0;this.push=[0,0,0];this.vm=0;this.air=0;this.cad=0;this.s=0;this.sp=0;this.tours=0;this.cap=0;this.lat=0;this.n=0;this.oeil.zero();this.vu=[];this.eh=0;this.et=[0,0,0,0,0];this.ch=new Float64Array(J.length).fill(.15);this.chaud=.15;this.vc=this.v;this.a1=new Float32Array(18);this.regle()}
  regle(){const P=Object.assign({v0:.3,v1:1.2,duty0:.64,duty1:.6,f0:.75,f1:.95},this.pol.P),u=clamp(((this.vc??this.v)-P.v0)/(P.v1-P.v0),0,1);this.fr=P.f0+(P.f1-P.f0)*u;this.du=P.duty0+(P.duty1-P.duty0)*u}
  pas(){const d=this.d,q=d.qpos,w=d.qvel,R=d.xmat,b=9*iB;let fx=-R[b+1],fy=-R[b+4];const yaw=Math.atan2(fx,-fy),n=Math.hypot(fx,fy)+1e-9;fx/=n;fy/=n;const vf=w[0]*fx+w[1]*fy;
    // moteur trop chaud : il ralentit de lui-même, puis reprend
    if(this.reel){const cible=this.v*clamp(1-2.5*(this.chaud-.85),.45,1);this.vc+=clamp(cible-this.vc,-.02,.02)}else this.vc=this.v;this.regle();
    const[s,lat,cap,k]=projette(q[0],q[1],this.r);if(s-this.sp<-this.T/2)this.tours++;if(s-this.sp>this.T/2)this.tours--;this.sp=s;this.s=s+this.T*this.tours;this.cap=cap;this.lat=lat;
    const o=new Float32Array(NO);let e=yaw-cap+clamp(this.ga*lat,-.35,.35);e-=2*Math.PI*Math.round(e/2/Math.PI);
    o[0]=vf;o[1]=-w[0]*fy+w[1]*fx;o[2]=w[2];o[3]=-.5*w[4];o[4]=.5*w[3];o[5]=.5*w[5];o[6]=R[b+7];o[7]=-R[b+6];o[8]=-R[b+8];o[9]=this.vc;o[10]=(this.du-.5)*5;o[11]=this.fr;o[12]=2*clamp(e,-.5,.5);o[13]=Math.sin(2*Math.PI*this.ph);o[14]=Math.cos(2*Math.PI*this.ph);
    for(let i=0;i<NA;i++){const j=J[acts[i]];o[15+i]=q[j.q]-this.Q0[i];o[32+i]=.1*w[j.v];o[49+i]=this.a[i]}
    // ce que le robot « voit » : virage et deux prochains obstacles de la ligne droite
    o[66]=5*k*this.vc;const demi=this.T/2,sl=s%demi;let V;
    if(this.reel){ // capteurs : vitesse estimée, centrale inertielle, lignes du couloir et caméra, avec leurs erreurs
      const E=this.et,q5=Math.sqrt(.08);for(let i=0;i<3;i++){E[i]+=-E[i]*.04+.1*q5*G();o[i]+=E[i]+.03*G();o[3+i]+=.04*G();o[6+i]+=.02*G()}E[3]+=-E[3]*.04+.02*q5*G();E[4]+=-E[4]*.04+.01*q5*G();o[12]=2*clamp(e+E[4]+this.ga*E[3],-.5,.5);for(let i=0;i<NA;i++){o[15+i]+=.01*G();o[32+i]+=.02*G()}
      this.eh+=.02*E[0];V=[];const H=9*iH,x=d.xpos,c0=[0,1,2].map(i=>x[3*iH+i]-.13*R[H+3*i+1]+.006*R[H+3*i+2]),tx=Math.sin(cap),ty=-Math.cos(cap);this.cam0=c0;
      if(OB.length&&sl<LD+1){const ba=this.s-sl,ob=OB.filter(x=>x[1]>sl-1&&x[0]-sl<6).map(([a,b,h])=>[a+ba,b+ba,h]);this.oeil.tf-=.02;if(this.oeil.tf<=0){this.oeil.tf+=1/30;this.oeil.image(this.s+(c0[0]-q[0])*tx+(c0[1]-q[1])*ty,c0[2],tx,ty,R,H,ob,this.eh,this.n)}this.oeil.fusion(this.n);V=this.oeil.lire(this.s+this.eh)}this.vu=V;this.n++}
    else V=(sl<LD+1?OB.filter(x=>x[1]>sl-.45&&x[0]-sl<4).slice(0,2):[]).map(x=>[x[0]-sl,Math.min(4,x[1]-sl),x[2]]);
    o[66]=5*k*this.vc;for(let z=0;z<2;z++){const x=V[z];o[67+3*z]=x?.5*Math.max(-2,x[0]):2;o[68+3*z]=x?.5*x[1]:2;o[69+3*z]=x?5*x[2]:0}
    if(!this.ko){this.a1=this.a;this.a=this.pol.f(o);for(let i=0;i<NA;i++)this.a[i]=clamp(this.a[i],-6,6)}this.cad+=(clamp(this.a[17],-2,2)-this.cad)*.3;
    const F=d.qfrc_applied,X=d.xfrc_applied,pu=this.push[2]>0;X[6*iT]=pu?this.push[0]:0;X[6*iT+1]=pu?this.push[1]:0;this.push[2]--;
    let vol=0;const mou=this.ko?.15:1,u=[],c2=new Float64Array(J.length);
    for(let z=0;z<10;z++){for(let i=0;i<J.length;i++){const j=J[i];let t=j.a>=0?this.Q0[j.a]+SC[j.a]*(this.reel&&z<5?this.a1:this.a)[j.a]:this.tg[i];t=clamp(t,j.lo,j.hi);const v=w[j.v],[kp,kd,pk,w0]=j.m;let c=mou*kp*(t-q[j.q])-kd*v;const l=pk*clamp(2*(1-Math.abs(v)/w0),0,1);u[i]=v>0?clamp(c,-pk,l):clamp(c,-l,pk)}
      for(const k of[4,10]){const a=acts[k],b=acts[k+1],r=Math.abs(u[a])/240+Math.abs(u[b])/87;if(r>1){u[a]/=r;u[b]/=r}}
      for(let i=0;i<J.length;i++)c2[i]+=u[i]*u[i]/10;for(let i=0;i<J.length;i++)F[J[i].v]=u[i]-Math.tanh(w[J[i].v]/.1);M.mj_step(model,d);if(!d.ncon)vol++}
    if(!this.ko){let m=0;for(let i=0;i<J.length;i++){const c=CONT[J[i].b];if(!c)continue;this.ch[i]+=(c2[i]/c/c-this.ch[i])*.02/TCH;if(this.ch[i]>m){m=this.ch[i];this.mot=J[i].b}}this.chaud=m}
    this.air+=(vol/10-this.air)*.02;this.vm+=(vf-this.vm)*.03;this.ph+=this.fr*(1+.2*this.cad)*.02;this.ph-=Math.floor(this.ph);this.t+=.02;if(!this.ko&&(q[2]-(sl<LD?sol(sl):0)<.6||R[b+8]<.65))this.ko=this.t;if(!Number.isFinite(q[2]))this.zero()}
  get dist(){return this.s}
}
