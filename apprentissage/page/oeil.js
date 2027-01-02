// Caméra de profondeur dans la tête et carte du relief : même calcul que l'apprentissage (env.cpp, cam.h).
// Classe RealSense D435i : 87° x 58°, base 50 mm, 30 images/s ; inclinée de 35°, retard 100 ms, erreur stéréo en z², pixels perdus.
const NCE=160,NL=96,PAS=.04,INC=35*Math.PI/180,FOV=58*Math.PI/180,mod=c=>((c%NCE)+NCE)%NCE;
let g2=null;export const G=()=>{if(g2!==null){const x=g2;g2=null;return x}const r=Math.sqrt(-2*Math.log(1-Math.random())),a=2*Math.PI*Math.random();g2=r*Math.sin(a);return r*Math.cos(a)};
const K=1; // mêmes erreurs que pendant l’apprentissage
export class Oeil{
  constructor(){this.H=new Float32Array(NCE);this.id=new Int32Array(NCE);this.nv=new Uint16Array(NCE);this.Px=new Float64Array(3*NL);this.Ph=new Float64Array(3*NL);this.zero()}
  zero(){this.id.fill(-999999);this.Q=[];this.tf=0;this.a=this.b=0;this.ni=this.rej=0;this.bp=K*.3*Math.PI/180*G();this.bz=K*.005*G();this.pos=[0,0,0]}
  // s0,z0 : caméra ; fx,fy : sens de la course ; R : orientation de la tête (o = début dans le tableau) ; ob : obstacles en abscisse ; sh : erreur de position
  image(s0,z0,fx,fy,R,o,ob,sh,t){const ec=1+K*.01*G(),er=this.bp+K*.2*Math.PI/180*G(),zc=z0+this.bz,{Px,Ph}=this;let np=0;
    for(let c=-1;c<=1;c++)for(let l=0;l<NL;l++){const th=INC+((l+.5)/NL-.5)*FOV,co=Math.cos(th),si=Math.sin(th),lx=.12*c,w0=R[o]*lx-R[o+1]*co-R[o+2]*si,w1=R[o+3]*lx-R[o+4]*co-R[o+5]*si,dz=R[o+6]*lx-R[o+7]*co-R[o+8]*si,ds=w0*fx+w1*fy;
      let T=1e9;if(dz<-1e-3)T=-z0/dz;if(ds>1e-3)for(const[a,b,h]of ob){const t1=(a-s0)/ds;if(t1>0&&t1<T){const z=z0+t1*dz;if(z>=0&&z<=h)T=t1}if(dz<-1e-3){const t2=(h-z0)/dz;if(t2>0&&t2<T){const x=s0+t2*ds;if(x>=a&&x<=b)T=t2}}}
      const ca=Math.cos(th-INC);let zz=T*ca;if(zz>5||zz<.3||Math.random()<.02*K)continue;zz=zz*ec+K*.0018*zz*zz*G();const tm=zz/ca,be=Math.atan2(-dz,ds)+er,nn=Math.hypot(ds,dz)*tm,X=nn*Math.cos(be);Px[np]=X;Ph[np++]=zc-nn*Math.sin(be)-(this.a+this.b*X)}
    if(np>40){const tr=Ph.slice(0,np).sort();let m=tr[np>>2]+.004;if(this.ni>10&&Math.abs(m)>.025){m=0;if(++this.rej>12){let nb=0;for(let i=0;i<np;i++)nb+=Math.abs(Ph[i])<.03;if(nb<np/12)this.ni=0;this.rej=0}}else this.rej=0;
      let A=m,B=0;for(let it=0;it<2;it++){let S0=0,S1=0,S2=0,Y0=0,Y1=0;for(let i=0;i<np;i++)if(Math.abs(Ph[i]-A-B*Px[i])<(it?.02:.028)){const X=Px[i];S0++;S1+=X;S2+=X*X;Y0+=Ph[i];Y1+=Ph[i]*X}S2+=S0*.02;if(S0<20)break;B=(S0*Y1-S1*Y0)/(S0*S2-S1*S1);A=(Y0-B*S1)/S0;if(it){const g=this.ni<=10?.5:.08;this.ni++;this.a+=g*A;this.b+=g*B;for(let i=0;i<np;i++)Ph[i]-=A+B*Px[i]}}}
    const M=new Map;for(let i=0;i<np;i++){const c=Math.floor((Px[i]+s0+sh)/PAS),h=M.get(c);if(h===undefined||Ph[i]>h)M.set(c,Ph[i])}this.Q.push([t+5,M])}
  fusion(t){while(this.Q.length&&this.Q[0][0]<=t){for(const[c,h]of this.Q.shift()[1]){const m=mod(c);if(this.id[m]===c){this.H[m]+=.5*(h-this.H[m]);this.nv[m]++}else{this.id[m]=c;this.H[m]=h;this.nv[m]=1}}}}
  val(c){const m=mod(c);return this.id[m]===c&&(this.nv[m]>1||this.H[m]>.06)?this.H[m]:0}
  lire(sh){const o=[];let deb=0,fin=0,dans=false,hm=0;const c0=Math.floor((sh-1)/PAS),c1=Math.floor((sh+4)/PAS),tr=[];for(let c=c0;c<=c1;c++){const m=mod(c);if(this.id[m]===c)tr.push(this.H[m])}tr.sort((a,b)=>a-b);const me=tr.length>20?tr[tr.length>>1]:0,g0=Math.abs(me)<.032?Math.max(0,me):0,clos=()=>{dans=false;while(deb<fin&&this.val(deb)<.5*hm)deb++;while(fin>deb&&this.val(fin)<.5*hm)fin--;let A=(deb+.5)*PAS-sh,B=(fin+.5)*PAS-sh;if(B-A<.06){A-=.03;B+=.03}if(B>-.45&&o.length<2)o.push([A,Math.min(4,B),hm])};
    for(let c=c0;c<=c1&&o.length<2;c++){const x=c*PAS-sh,h=this.val(c);if(h-g0>.027+.006*Math.max(0,x-1.5)){if(!dans){dans=true;deb=c;hm=0}fin=c;hm=Math.max(hm,h)}else if(dans&&c-fin>2)clos()}if(dans&&o.length<2)clos();return o}
}
