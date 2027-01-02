// Des centaines de robots Asimov2 simulés en parallèle (MuJoCo + threads).
#include <mujoco/mujoco.h>
#include <thread>
#include <vector>
#include <atomic>
#include <condition_variable>
#include <mutex>
#include <functional>
#include <random>
#include <cmath>
#include <cstring>
#include <algorithm>
#include <string>
using std::vector; typedef double D;
static const int NA=17,NAA=18,NO=73,NX=13,NR=23,NB=5;
static const char*JA[NA]={"hanche_g","roulis_h_g","rot_h_g","genou_g","cheville_g","roulis_c_g","hanche_d","roulis_h_d","rot_h_d","genou_d","cheville_d","roulis_c_d","taille","epaule_g","coude_g","epaule_d","coude_d"};
struct Mot{const char*n;D kp,kd,pic,cont,w0;};
// pic / continu : fiches ENCOS. w0 : vitesse à vide en rad/s sous 48 V (fiches 72 V ramenées à 48 V pour A7225 et A9025)
static const Mot MT[]={{"hanche",250,8,320,72,15.8},{"roulis_h",300,10,320,72,15.8},{"rot_h",150,5,200,44,17.4},{"genou",250,7,200,44,17.4},{"cheville",150,4,240,80,12.57},{"roulis_c",80,1.5,87,29,34.},{"taille",200,6,200,44,17.4},{"epaule",80,3,120,40,12.57},{"roulis_e",80,3,75,25,12.25},{"rot_b",60,2,75,25,12.25},{"coude",60,2,75,25,12.25},{"poignet",30,1,36,12,17.4},{"cou",30,1,36,12,17.4},{"tang_c",30,1,36,12,17.4}};
struct Jt{int q,v,a;Mot m;D tgt,lo,hi;};   // a = indice d'action ou -1
struct Env;
#include "cam.h"
struct Env{Cam cam;D ve[3],le,he,gy[3],jo[40],gg[2],sh,puis,per[6];mjModel*m;mjData*d;std::mt19937 g;D act[NA],pact[NA],ppact[NA];D v,duty,freq,ph,head;int t,T,tv,np;D push[2];int pn;D fr,ms,kpk;int lat;
  D air[2];D F[2];D pF[2];D tau[40];D tpk[40];D t2[40];D lastv;D Fmax;bool fresh;D vmean; D th[40]; D cad; D psi,lat_,s,kap,px,py; int tk; int ty; D by0[NB],by1[NB],bh[NB]; D gs; D trip; D evf,evh;};
struct Cfg{D v0,v1,duty0,duty1,f0,f1,push,noise,rand,hsw,coude,roulis,accel,obst,hobs,courb,rotb,allure,reel,W[NR];int H,Tmax;};
static Cfg C; static vector<Env> E; static vector<Jt> J; static int N,nsub; static int jb[NA]; static int pied[2],tibia[2],cuisse[2],croix_[2],bass,torse,tete; static int bm[NB],bg[NB];static D q0[NA],Asc[NA],MASS; static D SOL[6][3];
struct Pool{vector<std::thread> th;std::mutex mu;std::condition_variable c1,c2;int gen=0,left=0;std::atomic<int> next;std::function<void(int)> f;int n;
  void start(int k){for(int i=0;i<k;i++)th.emplace_back([this]{int g=0;for(;;){{std::unique_lock<std::mutex>l(mu);c1.wait(l,[&]{return gen!=g;});g=gen;}int i;while((i=next.fetch_add(8))<n)for(int j=i;j<i+8&&j<n;j++)f(j);{std::lock_guard<std::mutex>l(mu);if(--left==0)c2.notify_all();}}});}
  void run(int nn,std::function<void(int)> ff){std::unique_lock<std::mutex>l(mu);n=nn;f=ff;next=0;left=th.size();gen++;c1.notify_all();c2.wait(l,[&]{return left==0;});}};
static Pool*P;
static D sqr_(D x){return x*x;}
static D U(Env&e,D a,D b){return a+(b-a)*std::uniform_real_distribution<D>(0,1)(e.g);}
static D G(Env&e){return std::normal_distribution<D>(0,1)(e.g);}
static void cmd(Env&e){e.v=U(e,C.v0,C.v1);if(C.allure>0&&C.v1>2&&e.ty>=0)e.v=std::min(e.v,U(e,2,3.2));D u=C.v1>C.v0?(e.v-C.v0)/(C.v1-C.v0):.5;D k=C.rand; // cadence et appui suivent la vitesse, avec variété
  e.freq=C.f0+(C.f1-C.f0)*u+k*U(e,-.12,.12);e.duty=C.duty0+(C.duty1-C.duty0)*u+k*U(e,-.03,.03);e.tv=150+(int)U(e,0,200);}
static D sol(const Env&e,D y,D mar=0){D h=0,s=-y;if(e.ty<0)return 0;for(int i=0;i<NB;i++)if(s>e.by0[i]-mar&&s<e.by1[i]+mar)h=std::max(h,e.bh[i]);return h;}
static void pose(Env&e,int i){mjModel*m=e.m;int g=bg[i],mc=m->body_mocapid[bm[i]];D L=(e.by1[i]-e.by0[i])/2,H=e.bh[i];if(H<=0){e.d->mocap_pos[3*mc+2]=-9;return;}
  m->geom_size[3*g]=3;m->geom_size[3*g+1]=L;m->geom_size[3*g+2]=H/2+.1;m->geom_rbound[g]=sqrt(9+L*L+sqr_(H/2+.1));for(int k=0;k<3;k++){m->geom_aabb[6*g+k]=0;m->geom_aabb[6*g+3+k]=m->geom_size[3*g+k];}
  e.d->mocap_pos[3*mc]=0;e.d->mocap_pos[3*mc+1]=-(e.by0[i]+L);e.d->mocap_pos[3*mc+2]=H/2-.1;}
// ty : 0 haies, 1 plateformes, 2 planches, 3 mélange ; evh : hauteur imposée à l'examen
static void nouvel(Env&e,int i,D ap){int t=e.ty==3?(int)U(e,0,2.999):e.ty;D gap,L,h;D k=C.hobs;
  if(t==0){gap=U(e,4.5,9);L=.06;h=.05+k*U(e,.03,.25);}else if(t==1){gap=U(e,2.5,7);L=U(e,1.2,4);h=.02+k*U(e,.03,.15);}else{gap=U(e,.6,2);L=U(e,.15,.6);h=.01+k*U(e,.01,.07);}
  if(e.evh>0){h=e.evh;if(t==0)gap=8;if(t==1){gap=6;L=2.5;}if(t==2){gap=1.3;L=.4;}gap+=U(e,-.3,.3);}
  e.by0[i]=ap+gap;e.by1[i]=e.by0[i]+L;e.bh[i]=h;pose(e,i);}
void Cam::zero(Env&e,D k){for(int i=0;i<NCE;i++)id[i]=-999999;for(auto&q:Q)q.n=0;tf=0;a=b=0;ni=rej=0;bp=k*.3*M_PI/180*G(e);bz=k*.005*G(e);ret=k>0?3+(int)U(e,0,3.999):4;}
void Cam::image(Env&e,D s0,D z0,D fx,D fy,const D*R,int t,D sh){ // fx,fy : avant de la ligne droite
  Im*q=0;for(auto&x:Q)if(x.n==0){q=&x;break;}if(!q)return;D k=C.reel,ec=1+k*.01*G(e),er=bp+k*.2*M_PI/180*G(e),zc=z0+bz;static thread_local float mx[NCE];static thread_local int ci[NCE];int n=0;D S0=0,S1=0,S2=0,Y0=0,Y1=0;static thread_local D Px[3*NL],Ph[3*NL];int np=0;
  for(int c=-1;c<=1;c++)for(int l=0;l<NL;l++){D th=INC+((l+.5)/NL-.5)*FOV,co=cos(th),si=sin(th),lx=.12*c;D w[3];for(int j=0;j<3;j++)w[j]=R[3*j]*lx-R[3*j+1]*co-R[3*j+2]*si;D ds=w[0]*fx+w[1]*fy,dz=w[2];
    D T=1e9;if(dz<-1e-3)T=-z0/dz;if(e.ty>=0&&ds>1e-3)for(int i=0;i<NB;i++){if(e.bh[i]<=0)continue;D t1=(e.by0[i]-s0)/ds;if(t1>0&&t1<T){D z=z0+t1*dz;if(z>=0&&z<=e.bh[i])T=t1;}if(dz<-1e-3){D t2=(e.bh[i]-z0)/dz;if(t2>0&&t2<T){D x=s0+t2*ds;if(x>=e.by0[i]&&x<=e.by1[i])T=t2;}}}
    D ca=cos(th-INC),zz=T*ca;if(zz>5||zz<.3||U(e,0,1)<.02*k)continue;zz=zz*ec+k*.0018*zz*zz*G(e);D tm=zz/ca,be=atan2(-dz,ds)+er,nn=sqrt(ds*ds+dz*dz)*tm;D X=nn*cos(be),h=zc-nn*sin(be)-(a+b*X);Px[np]=X;Ph[np++]=h;}
  if(np>40){static thread_local D tr[3*NL];memcpy(tr,Ph,np*sizeof(D));std::nth_element(tr,tr+np/4,tr+np);D m=tr[np/4]+.004;if(ni>10&&fabs(m)>.025){m=0;if(++rej>12){int nb=0;for(int i=0;i<np;i++)nb+=fabs(Ph[i])<.03;if(nb<np/12)ni=0;rej=0;}}else rej=0;for(int it=0;it<2;it++){S0=S1=S2=Y0=Y1=0;static thread_local D A_,B_;if(!it)A_=m,B_=0;for(int i=0;i<np;i++)if(fabs(Ph[i]-A_-B_*Px[i])<(it?.02:.028)){D X=Px[i];S0+=1;S1+=X;S2+=X*X;Y0+=Ph[i];Y1+=Ph[i]*X;}S2+=S0*.02;D de=S0*S2-S1*S1;if(S0<20)break;B_=(S0*Y1-S1*Y0)/de;A_=(Y0-B_*S1)/S0;if(it){D g_=ni<=10?.5:.08;ni++;a+=g_*A_;b+=g_*B_;for(int i=0;i<np;i++)Ph[i]-=A_+B_*Px[i];}}}
  D dec=sh-e.s;for(int i=0;i<np;i++){int cc=(int)floor((Px[i]+s0+dec)/PAS);int j=0;for(j=n-1;j>=0;j--)if(ci[j]==cc)break;if(j<0){if(n>=NCE)continue;j=n++;ci[j]=cc;mx[j]=-9;}mx[j]=std::max(mx[j],(float)Ph[i]);}
  for(int i=0;i<n;i++){q->c[i]=ci[i];q->h[i]=mx[i];}q->n=n;q->t=t+ret;}
static void voir(Env&e){const mjData*d=e.d;D k=C.reel;for(int i=0;i<3;i++)e.ve[i]+=-e.ve[i]*.02/.5+k*.1*sqrt(2*.02/.5)*G(e); // vitesse estimée : erreur lente de 0,1 m/s
  e.sh+=.02*e.ve[0];e.le+=-e.le*.02/.5+k*.02*sqrt(.08)*G(e);e.he+=-e.he*.02/.5+k*.01*sqrt(.08)*G(e);
  if(e.ty<0){for(int z=0;z<2;z++){e.per[3*z]=e.per[3*z+1]=4;e.per[3*z+2]=0;}return;}
  e.cam.tf-=.02;if(e.cam.tf<=0){e.cam.tf+=1/30.;const D*R=d->xmat+9*tete,*p=d->xpos+3*tete;D o[3];D off[3]={0,-.13,.006};mju_mulMatVec(o,R,off,3,3);D s0=-(p[1]+o[1]);e.cam.image(e,s0,p[2]+o[2],0,-1,R,e.t,e.s+e.sh);}
  e.cam.fusion(e.t);e.cam.lire(e.s+e.sh,e.per);}
static void feet(const Env&e,int z,D*p,D*low,D*lowd=0,D*bt=0){if(bt){bt[0]=-1e9;bt[1]=1e9;bt[2]=1e9;}if(lowd)*lowd=1e9;const mjData*d=e.d;int b=pied[z];*low=1e9;D c[3]={0,0,0};for(int i=0;i<6;i++){D r[3];mju_mulMatVec(r,d->xmat+9*b,SOL[i],3,3);for(int k=0;k<3;k++){r[k]+=d->xpos[3*b+k];c[k]+=r[k]/6;}D zz=r[2]-.006;if(bt){bt[0]=std::max(bt[0],-r[1]);bt[1]=std::min(bt[1],-r[1]);bt[2]=std::min(bt[2],zz);}*low=std::min(*low,zz-sol(e,r[1]));if(lowd)*lowd=std::min(*lowd,zz-sol(e,r[1],.10));}mju_copy3(p,c);}
static void reset(Env&e){mjModel*m=e.m;mjData*d=e.d;mj_resetData(m,d);D k=C.rand;e.ph=U(e,0,1);if(!k)e.ph=.0;
  for(auto&j:J){D t=j.a>=0?q0[j.a]:j.tgt;d->qpos[j.q]=t+k*.05*G(e);}
  d->qpos[2]=.974;mj_kinematics(m,d);D p[3],l1,l2;feet(e,0,p,&l1);feet(e,1,p,&l2);d->qpos[2]+=-std::min(l1,l2)+.001;
  cmd(e);e.lastv=0;D vi=k?(U(e,0,1)<.4?0:U(e,0,1)*e.v):0;d->qvel[1]=-vi;e.vmean=vi; if(k){d->qvel[0]=.1*G(e);}
  memset(e.act,0,sizeof e.act);memset(e.pact,0,sizeof e.pact);memset(e.ppact,0,sizeof e.ppact);e.t=0;e.T=C.Tmax;e.np=50+(int)U(e,0,200);e.pn=0;e.head=0;e.psi=0;e.s=0;e.px=d->qpos[0];e.py=d->qpos[1];e.lat_=0;e.gs=0;e.trip=0;e.cad=0;e.kap=0;e.tk=100+(int)U(e,0,150);for(size_t i=0;i<J.size();i++)e.th[i]=.5*sqr_(J[i].m.cont);
  if(k){e.lat_=U(e,-.4,.4);{D a=U(e,0,1);e.ty=U(e,0,1)<C.obst?(C.v1>2?(a<.6?0:a<.75?1:a<.82?2:3):(a<.35?0:a<.7?1:a<.8?2:3)):-1;}if(e.ty<0&&C.courb>0&&U(e,0,1)<.8)e.kap=C.courb*U(e,-1,1);}
  if(C.allure>0&&C.v1>2&&e.ty>=0)e.v=std::min(e.v,U(e,2,3.2));{D a=1.5;for(int i=0;i<NB;i++){if(e.ty>=0){nouvel(e,i,a);a=e.by1[i];}else{e.bh[i]=0;pose(e,i);}}}e.F[0]=e.F[1]=0;e.Fmax=0;memset(e.t2,0,sizeof e.t2);memset(e.tpk,0,sizeof e.tpk);
  e.kpk=1+k*U(e,-.12,.12);{D R=C.reel;e.lat=k?(int)U(e,0,R>0?15.99:nsub*.99):(R>0?5:0);e.puis=1+k*R*U(e,-.1,.1);for(int i=0;i<3;i++){e.ve[i]=.1*R*G(e);e.gy[i]=k*R*U(e,-.04,.04);}for(int i=0;i<2;i++)e.gg[i]=k*R*.008*G(e);for(int i=0;i<40;i++)e.jo[i]=k*R*U(e,-.02,.02);e.le=e.he=0;e.sh=0;
    D gx=k*R*U(e,-.012,.012),gy=k*R*U(e,-.012,.012);m->opt.gravity[0]=9.81*gx;m->opt.gravity[1]=9.81*gy;e.cam.zero(e,R*(k>0?1:.5));}mj_forward(m,d);voir(e);}
// phase de contact voulue : appui pour ph dans [0,duty]
static D sched(D ph,D duty){ph-=floor(ph);return ph<duty?1:0;}
static void base(const Env&e,D*vf,D*wb,D*gb,D*yaw){const mjData*d=e.d;const D*R=d->xmat+9*bass;D fx=-R[1],fy=-R[4];D y=atan2(fx,-fy);*yaw=y; // 0 = face à -y ; positif vers +x (gauche)
  D n=std::hypot(fx,fy)+1e-9;fx/=n;fy/=n;const D*v=d->qvel;vf[0]=v[0]*fx+v[1]*fy;vf[1]=v[0]*(-fy)+v[1]*fx;vf[2]=v[2];
  wb[0]=-v[4];wb[1]=v[3];wb[2]=v[5];gb[0]=R[7];gb[1]=-R[6];gb[2]=-R[8];}
static void obs(Env&e,float*o,float*x){D vf[3],wb[3],gb[3],y;base(e,vf,wb,gb,&y);D s=C.noise;const mjData*d=e.d;
  for(int i=0;i<3;i++){o[i]=vf[i]+(C.reel>0?e.ve[i]+.03*G(e):s*.08*G(e));o[3+i]=.5*(wb[i]+e.gy[i]+s*.08*G(e));o[6+i]=gb[i]+(i<2?e.gg[i]:0)+s*.02*G(e);x[i]=vf[i];}
  o[9]=e.v;o[10]=(e.duty-.5)*5;o[11]=e.freq;D h=remainder(y-e.head+e.he+C.accel*e.le,2*M_PI);o[12]=2*mju_clip(h,-.5,.5);o[13]=sin(2*M_PI*e.ph);o[14]=cos(2*M_PI*e.ph);
  for(int i=0;i<NA;i++){Jt&j=J[jb[i]];o[15+i]=d->qpos[j.q]-q0[i]+e.jo[i]+s*.01*G(e);o[32+i]=.1*(d->qvel[j.v]+s*.2*G(e));o[49+i]=e.act[i];}
  o[66]=5*e.kap*e.v;if(C.reel>0){for(int z=0;z<2;z++){o[67+3*z]=.5*std::max(-2.,e.per[3*z]);o[68+3*z]=.5*e.per[3*z+1];o[69+3*z]=5*e.per[3*z+2];}}else {int a=-1,b=-1;if(e.ty>=0)for(int i=0;i<NB;i++)if(e.by1[i]>e.s-.45){if(a<0||e.by0[i]<e.by0[a]){b=a;a=i;}else if(b<0||e.by0[i]<e.by0[b])b=i;}
   for(int z=0;z<2;z++){int i=z?b:a;D f=4,g=4,hh=0;if(i>=0&&e.by0[i]-e.s<4){D er=s*.02*G(e);f=e.by0[i]-e.s+er;g=std::min(4.,e.by1[i]-e.s+er);hh=e.bh[i]+s*.008*G(e);}o[67+3*z]=.5*f;o[68+3*z]=.5*g;o[69+3*z]=5*hh;}}
  x[11]=e.th[jb[0]]/5184;x[12]=e.th[jb[6]]/5184;
  for(int z=0;z<2;z++){D p[3],l;feet(e,z,p,&l);x[3+z]=10*l;x[5+z]=e.F[z]/(MASS*9.81);}
  x[7]=e.ms-1;x[8]=e.fr-.8;x[9]=e.pn>0?e.push[0]/300:0;x[10]=e.pn>0?e.push[1]/300:0;}
static D torque(const Jt&j,D u,D w){ // couple crête jusqu'à la moitié de la vitesse à vide, puis baisse jusqu'à 0 ; freinage : couple crête
  D up=j.m.pic,dn=-j.m.pic;D s=fabs(w)/j.m.w0;D lim=j.m.pic*mju_clip(2*(1-s),0,1);if(w>0)up=lim;else dn=-lim;return mju_clip(u,dn,up);}
static void sim(Env&e,const float*a,float*log){ // un pas de commande : 20 ms
  mjModel*m=e.m;mjData*d=e.d;memcpy(e.ppact,e.pact,sizeof e.act);memcpy(e.pact,e.act,sizeof e.act);for(int i=0;i<NA;i++)e.act[i]=mju_clip(a[i],-6,6);e.cad+=(mju_clip(a[NA],-2,2)-e.cad)*.3;e.trip=0;
  e.pF[0]=e.F[0];e.pF[1]=e.F[1];e.Fmax=0;D Fm[2]={0,0};for(auto&x:e.tau)x=0;
  if(e.pn==0&&C.push>0&&--e.np<=0){D t=U(e,0,2*M_PI),f=C.push*U(e,.3,1);e.push[0]=f*cos(t);e.push[1]=f*sin(t);e.pn=5;e.np=100+(int)U(e,0,200);}
  d->xfrc_applied[6*torse]=e.pn>0?e.push[0]:0;d->xfrc_applied[6*torse+1]=e.pn>0?e.push[1]:0;if(e.pn>0)e.pn--;
  for(int s=0;s<nsub;s++){const D*A=s<e.lat-nsub?e.ppact:s<e.lat?e.pact:e.act;D tp[2]={0,0};
    for(size_t k=0;k<J.size();k++){Jt&j=J[k];D t=j.a>=0?q0[j.a]+Asc[j.a]*A[j.a]:j.tgt;t=mju_clip(t,j.lo,j.hi);D w=d->qvel[j.v];D u=torque(j,e.kpk*(j.m.kp*(t-d->qpos[j.q])-j.m.kd*w),w)*e.puis;
      int z=k%1;(void)z;e.tau[k]+=u*u/nsub;d->qfrc_applied[j.v]=u-tanh(w/.1);e.t2[k]=u;}
    // cheville : deux moteurs communs, |tangage|/240 + |roulis|/87 <= 1
    for(int z=0;z<2;z++){int a_=jb[4+6*z],b_=jb[5+6*z];D r=fabs(e.t2[a_])/240+fabs(e.t2[b_])/87;if(r>1){for(int k:{a_,b_}){D u=e.t2[k]/r;d->qfrc_applied[J[k].v]+=u-e.t2[k];e.t2[k]=u;}}}
    for(size_t k=0;k<J.size();k++)e.tpk[k]=std::max(e.tpk[k],fabs(e.t2[k]));
    mj_step(m,d);
    D F[2]={0,0};D f6[6];for(int c=0;c<d->ncon;c++){int b=m->geom_bodyid[d->contact[c].geom[1]];int g0=d->contact[c].geom[0],g1=d->contact[c].geom[1];int b0=m->geom_bodyid[g0],b1=m->geom_bodyid[g1];b=(b1==pied[0]||b1==pied[1]||b1==tibia[0]||b1==tibia[1])?b1:b0;mj_contactForce(m,d,c,f6);bool obs_=m->body_mocapid[b0]>=0||m->body_mocapid[b1]>=0;if(!obs_&&b0>0&&b1>0){e.trip+=f6[0]/nsub;continue;}
      if(obs_&&(fabs(d->contact[c].frame[2])<.7||b==tibia[0]||b==tibia[1])){e.trip+=f6[0]/nsub;continue;}F[b==pied[1]]+=f6[0];}
    for(int z=0;z<2;z++)Fm[z]+=F[z]/nsub;e.Fmax=std::max(e.Fmax,std::max(F[0],F[1]));
    if(log){int nq=m->nq,nt=J.size();float*l=log+s*(nq+nt+2+12);for(int i=0;i<nq;i++)l[i]=d->qpos[i];for(int i=0;i<nt;i++)l[nq+i]=e.t2[i];l[nq+nt]=F[0];l[nq+nt+1]=F[1];for(int i=0;i<12;i++)l[nq+nt+2+i]=d->qvel[J[jb[i]].v];}
  }
  e.F[0]=Fm[0];e.F[1]=Fm[1];for(size_t k=0;k<J.size();k++)e.th[k]+=(e.tau[k]-e.th[k])*.02/1.5;e.ph+=e.freq*(1+.2*e.cad)*.02;e.ph-=floor(e.ph);e.t++;
  {D dx=d->qpos[0]-e.px,dy=d->qpos[1]-e.py;e.px=d->qpos[0];e.py=d->qpos[1];D ds=(dx*sin(e.psi)-dy*cos(e.psi))/std::max(.3,1-e.kap*e.lat_);e.lat_+=dx*cos(e.psi)+dy*sin(e.psi);e.s+=ds;e.psi+=e.kap*ds;e.head=e.psi-mju_clip(C.accel*e.lat_,-.35,.35);
   if(C.rand&&e.ty<0&&C.courb>0&&--e.tk<=0){e.kap=U(e,0,1)<.25?0:C.courb*U(e,-1,1);e.tk=100+(int)U(e,0,200);}
   if(e.ty>=0){D der=-1e9;for(int i=0;i<NB;i++)der=std::max(der,e.by1[i]);for(int i=0;i<NB;i++)if(e.by1[i]<e.s-1.2){nouvel(e,i,der);der=e.by1[i];}}
   e.gs+=(sol(e,d->qpos[1])-e.gs)*.12;}if(C.rand&&--e.tv<=0)cmd(e);voir(e);}
static D sq(D x){return x*x;}
// Allure de référence, en degrés et en % du cycle (0 = pose du pied) : formes classiques de la course et de la marche humaines, adaptées aux butées du robot.
static const D CX[]={0,8,15,25,35,42,50,60,70,80,90,100},CH[]={34,30,24,9,-7,-5,8,28,42,46,40,34},CK[]={20,34,40,32,18,32,62,80,76,56,28,20};
static const D MX[]={0,10,15,30,45,55,62,73,80,88,95,100},MH[]={27,24,19,5,-8,-11,-5,14,24,29,28,27},MK[]={8,16,18,12,9,20,38,60,52,28,10,8};
static D inter(const D*X,const D*Y,D x){for(int i=1;i<12;i++)if(x<=X[i])return Y[i-1]+(Y[i]-Y[i-1])*(x-X[i-1])/(X[i]-X[i-1]);return Y[11];}
static void refer(D f,D duty,D v,D*h,D*k){bool run=duty<.5;D to=run?35:62;D x=f<duty?f/duty*to:to+(f-duty)/(1-duty)*(100-to);if(run){D a=mju_clip(.72+.28*(v-1.5)/2.5,.6,1.05);*h=14+a*(inter(CX,CH,x)-14);*k=22+a*(inter(CX,CK,x)-22);*k=std::min(*k,82.);}
  else{D a=mju_clip(.55+.45*(v-.3)/.9,.5,1.1);*h=7+a*(inter(MX,MH,x)-7);*k=10+(.35+.65*a)*(inter(MX,MK,x)-10);}}
static int reward(Env&e,float*r,float*T){const mjData*d=e.d;D vf[3],wb[3],gb[3],y;base(e,vf,wb,gb,&y);D t[NR]={0};const D*W=C.W;D BW=e.ms*MASS*9.81;bool run=e.duty<.5;
  e.vmean+=(vf[0]-e.vmean)*.02/.35; // vitesse moyenne sur un demi-pas environ
  t[0]=exp(-sq(e.vmean-e.v)/.06)*.6+exp(-sq(vf[0]-e.v)/.5)*.4; t[1]=exp(-sq(vf[1])/.06); D h=remainder(y-e.head,2*M_PI); t[2]=exp(-sq(h)/.04)*.5+exp(-sq(wb[2]-e.kap*vf[0])/.5)*.5;
  t[3]=exp(-20*(sq(gb[1])+sq(gb[0]-(run?.10:.03))));
  D p[2][3],low[2],lod[2],vp[2][3];D franchit=0;bool pres=false;if(e.ty>=0)for(int i=0;i<NB;i++)if(e.bh[i]>.03&&e.by0[i]-e.s<.7&&e.by1[i]-e.s>-.6)pres=true;D ck=0,slip=0,clr=0,inc=0;
  for(int z=0;z<2;z++){D bt[3];feet(e,z,p[z],&low[z],&lod[z],bt);if(e.F[z]<.05*BW&&e.ty>=0){D bes=0;for(int i=0;i<NB;i++)if(bt[1]<e.by1[i]+.03&&e.bh[i]>0&&!(e.by1[i]-e.by0[i]>1&&bt[1]>e.by0[i]+.1)){D x=e.by0[i]-bt[0];bes=std::max(bes,(e.bh[i]+.06)*mju_clip((.5-x)/.35,0,1));} // lever le pied avant l'obstacle
      if(bes>0)franchit+=sq(mju_clip((bes-bt[2])/.08,0,3));}if((!run||C.allure>0)&&e.F[z]>.05*BW&&e.ty>=0)for(int i=0;i<NB;i++)if(e.bh[i]>.06&&bt[2]<.5*e.bh[i]){D x=e.by0[i]-bt[0],m_=run&&e.bh[i]>.1?.30:.16;if(x>-.05&&x<m_)franchit+=sq(mju_clip((m_-x)/.08,0,2));} // marche : garder de la place devant l'obstacle
    D v6[6];mj_objectVelocity(e.m,d,mjOBJ_XBODY,pied[z],v6,0);D off[3]={p[z][0]-d->xpos[3*pied[z]],p[z][1]-d->xpos[3*pied[z]+1],p[z][2]-d->xpos[3*pied[z]+2]};D c[3];mju_cross(c,v6,off);for(int k=0;k<3;k++)vp[z][k]=v6[3+k]+c[k];
    D f=e.ph+(z?.5:0);f-=floor(f);D st=f<e.duty?1:0;D edge=std::min({fabs(f-e.duty),f,1-f});D wgt=mju_clip(edge/(run?.02:.05),0,1);bool on=e.F[z]>.05*BW;
    ck+=.5*wgt*((on==(st>0))?1:-1); if(st>0){slip+=wgt*(sq(vp[z][0])+sq(vp[z][1]))*(on?1:0);}
    else{D u=(f-e.duty)/(1-e.duty);D ref=C.hsw*pow(sin(M_PI*u),2);clr+=sq((low[z]-ref)/C.hsw)*(low[z]<ref?1:pres||C.allure>0?0:.3);}
    const D*R=d->xmat+9*pied[z];inc+=sq(R[6])+sq(std::min(0.,0.)); D cap=atan2(-R[1],R[4]);inc+=sq(cap-y)*1.; }
  if(run){D f=e.ph*2;f=(f-floor(f))/2;D m=std::min(f-e.duty,.5-f);if(m>.012){bool sol=e.F[0]>.01*BW||e.F[1]>.01*BW;ck+=sol?-2:3;}} // envol : les deux pieds en l'air
  if(pres)ck*=.35;t[4]=ck; t[5]=-std::min(slip,4.); t[6]=-std::min(clr,3.); t[7]=-inc;
  D fx=-sin(y)*0; (void)fx; D lx=cos(y),ly=sin(y); D dl=(p[0][0]-p[1][0])*lx+(p[0][1]-p[1][1])*ly; if(C.allure<=0)t[8]=-(sq(std::min(0.,dl-.20)/.1)+sq(std::max(0.,dl-.34)/.1));else{
    D cible=run?.075:.09,ec=0;const D*pb=d->xpos+3*bass;for(int z=0;z<2;z++){D sg=z?-1:1;const D*c=d->xpos+3*croix_[z],*k=d->xpos+3*tibia[z];D yc=sg*((c[0]-pb[0])*lx+(c[1]-pb[1])*ly),yk=sg*((k[0]-pb[0])*lx+(k[1]-pb[1])*ly);ec+=sq(mju_clip((yc-cible)/.03,-3,3))+.5*sq(mju_clip((yk-(cible+.15)/2)/.03,-3,3));}
    t[8]=-.5*ec*(pres?.5:1);
    D er=0;for(int z=0;z<2;z++){D f=e.ph+(z?.5:0);f-=floor(f);D h,k;refer(f,e.duty,e.v,&h,&k);D qh=-d->qpos[J[jb[6*z]].q]*180/M_PI,qk=d->qpos[J[jb[3+6*z]].q]*180/M_PI;er+=.5*(sq((qh-h)/12)+sq((qk-k)/16));}
    t[22]=(.5*exp(-er)+.5*exp(-er/5))*(pres?.4:1);if(pres)t[22]+=.3;}
  D tq=0,ar=0,dof=0,sat=0,lim=0;for(size_t k=0;k<J.size();k++){Jt&j=J[k];tq+=e.tau[k]/sq(j.m.cont)*(j.m.pic>=300||(j.m.pic==200&&j.m.kp==250)?2.:1.);D v=d->qvel[j.v];dof+=sq(d->qacc[j.v]);sat+=sq(std::max(0.,fabs(v)/j.m.w0-.6)/.4);D qn=d->qpos[j.q];lim+=sq(std::max(0.,qn-j.hi+.05)/.05)+sq(std::max(0.,j.lo+.05-qn)/.05);}
  for(int i=0;i<NA;i++)ar+=sq(e.act[i]-e.pact[i])+.5*sq(e.act[i]-2*e.pact[i]+e.ppact[i]);
  t[9]=-tq; t[10]=-ar; t[11]=-std::min(dof*1e-6,5.); t[12]=-sat; t[13]=-std::min(lim,5.);
  {D cz=0;for(int z=0;z<2;z++){D fl=d->qpos[J[jb[6*z]].q]*180/M_PI,ro=d->qpos[J[jb[6*z+1]].q]*180/M_PI;if(fl<-40)cz+=sq(std::max(0.,-ro-(11+.25*std::max(0.,70+fl)))/4);}t[13]-=std::min(4*cz,20.);} // cuisse contre bassin
  D des=0;for(int z=0;z<2;z++)if(e.F[z]<.05*BW&&low[z]<.05&&vp[z][2]<0){des+=sq(std::min(0.,vp[z][2]+.15)); // pose du pied : lente, à plat, genou plié
    if(run){const D*R=d->xmat+9*pied[z];des+=.5*sq(R[7])+.6*sq(std::max(0.,.45-d->qpos[J[jb[3+6*z]].q]));}}
  D xs=std::max(0.,e.Fmax/BW-(run?2.2:1.3));t[14]=-(xs<1?xs*xs:2*xs-1)-6*des;
  D ar2=0;for(int z=0;z<2;z++){D ho=d->qpos[J[jb[6*(1-z)]].q],hs=d->qpos[J[jb[6*z]].q];D ref=q0[13+2*z]+.55*(ho-hs)*.8;ar2+=sq(d->qpos[J[jb[13+2*z]].q]-ref)+.5*sq(d->qpos[J[jb[14+2*z]].q]-q0[14+2*z]);}
  t[15]=-ar2; D dv=0;for(int z=0;z<2;z++)dv+=sq(d->qpos[J[jb[1+6*z]].q])+sq(d->qpos[J[jb[2+6*z]].q])*2;dv+=sq(d->qpos[J[jb[12]].q]);t[16]=-(C.allure>0?.5:1)*dv;
  t[17]=-(C.allure>0?.5:1)*(sq(wb[0])+sq(wb[1])*.5); t[18]=-sq(std::max(0.,(run?.885:.925)-(d->qpos[2]-e.gs))/.05); t[19]=1;
  {D x=0;for(size_t k=0;k<J.size();k++)x+=std::max(0.,e.th[k]/sq(J[k].m.cont)-.75);t[20]=-std::min(x,4.);} t[21]=-franchit-2*std::min(e.trip/BW*5,2.);
  bool fall=d->qpos[2]-std::min(e.gs,sol(e,d->qpos[1]))<.62||fabs(e.lat_)>1.6||-gb[2]<.7||!std::isfinite(d->qpos[2]);D s=0;for(int i=0;i<NR;i++){D x=W[i]*t[i];if(!std::isfinite(x))x=0;s+=x;T[i]=t[i];}
  *r=.02*std::max(s,-40.0);if(fall)*r-=W[19]>0?2.:0;return fall?1:(e.t>=e.T?2:0);}
extern "C"{
int dims(int*o){o[0]=NAA;o[1]=NO;o[2]=NX;o[3]=NR;return E.empty()?0:E[0].m->nq;}
int init(const char*xml,int n,int seed,int th,int ns){char er[1000];mjModel*m=mj_loadXML(xml,0,er,1000);if(!m){printf("%s\n",er);return -1;}N=n;nsub=ns;J.clear();for(auto&e:E){mj_deleteData(e.d);mj_deleteModel(e.m);}E.clear();
  auto id=[&](const char*s){return mj_name2id(m,mjOBJ_BODY,s);};bass=id("bassin");torse=id("torse");pied[0]=id("pied_g");pied[1]=id("pied_d");tibia[0]=id("tibia_g");tibia[1]=id("tibia_d");croix_[0]=id("croix_g");croix_[1]=id("croix_d");tete=id("tete");for(int i=0;i<NB;i++){char b[9];snprintf(b,9,"obs%d",i);bm[i]=id(b);if(bm[i]<0)return -3;bg[i]=m->body_geomadr[bm[i]];}MASS=m->body_subtreemass[bass];
  int g=0;for(int i=0;i<m->ngeom;i++)if(m->geom_bodyid[i]==pied[0]&&m->geom_type[i]==mjGEOM_SPHERE)mju_copy3(SOL[g<6?g++:5],m->geom_pos+3*i);
  for(int i=1;i<m->njnt;i++){std::string s=mj_id2name(m,mjOBJ_JOINT,i);Jt j;j.q=m->jnt_qposadr[i];j.v=m->jnt_dofadr[i];j.a=-1;j.tgt=0;j.lo=m->jnt_range[2*i];j.hi=m->jnt_range[2*i+1];std::string b=s;if(b.size()>2&&b[b.size()-2]=='_'&&(b.back()=='g'||b.back()=='d'))b=b.substr(0,b.size()-2);
    bool ok=false;for(auto&x:MT)if(b==x.n){j.m=x;ok=true;}if(!ok)return -2;for(int a=0;a<NA;a++)if(s==JA[a]){j.a=a;jb[a]=J.size();}if(b=="roulis_e")j.tgt=C.roulis;if(b=="rot_b")j.tgt=C.rotb;J.push_back(j);}
  D a0[NA]={-.25,0,0,.45,-.20,0,-.25,0,0,.45,-.20,0,0,.05,C.coude,.05,C.coude};D s0[NA]={.5,.2,.2,.5,.35,.12,.5,.2,.2,.5,.35,.12,.2,.35,.2,.35,.2};memcpy(q0,a0,sizeof q0);memcpy(Asc,s0,sizeof s0);
  E.resize(n);for(int i=0;i<n;i++){Env&e=E[i];e.ty=-1;e.evh=0;e.kap=0;e.m=mj_copyModel(0,m);e.g.seed(seed*100003+i);e.d=mj_makeData(e.m);e.ms=1;e.fr=.8;
    if(C.rand){e.ms=U(e,.86,1.12);e.fr=U(e,.45,1.1);for(int b=1;b<m->nbody;b++){D s=e.ms*U(e,.93,1.07);e.m->body_mass[b]*=s;for(int k=0;k<3;k++)e.m->body_inertia[3*b+k]*=s;}for(int k=0;k<3;k++)e.m->body_ipos[3*torse+k]+=U(e,-.02,.02);e.ms=0;for(int b=1;b<m->nbody;b++)if(m->body_mocapid[b]<0)e.ms+=e.m->body_mass[b]/MASS;
      for(int g=0;g<m->ngeom;g++)e.m->geom_friction[3*g]=e.fr;mj_setConst(e.m,e.d);}}
  if(!P){P=new Pool;P->start(th);}return 0;}
void config(const double*c){D*p=(D*)&C;for(int i=0;i<19+NR;i++)p[i]=c[i];C.H=0;C.Tmax=(int)c[19+NR];for(auto&j:J){if(j.a<0&&std::string(j.m.n)=="roulis_e")j.tgt=C.roulis;if(j.a<0&&std::string(j.m.n)=="rot_b")j.tgt=C.rotb;}q0[14]=q0[16]=C.coude;}
void reset_all(float*o,float*x){P->run(N,[=](int i){reset(E[i]);obs(E[i],o+i*NO,x+i*NX);});}
// impose vitesse, cadence, appui, poussée (évaluation) ; NaN = inchangé
void setcmd(int i,D v,D f,D du){Env&e=E[i];if(v==v)e.v=v;if(f==f)e.freq=f;if(du==du)e.duty=du;e.tv=1<<30;}
void setphys(int i,D ms,D fr){Env&e=E[i];mjModel*m=e.m;for(int b=1;b<m->nbody;b++){m->body_mass[b]*=ms/e.ms;for(int k=0;k<3;k++)m->body_inertia[3*b+k]*=ms/e.ms;}e.ms=ms;e.fr=fr;for(int g=0;g<m->ngeom;g++)m->geom_friction[3*g]=fr;mj_setConst(m,e.d);}
void setobst(int i,int ty,D h){Env&e=E[i];e.ty=ty;e.evh=h;e.cam.zero(e,C.reel*(C.rand>0?1:.5));e.sh=0;D a=2;for(int k=0;k<NB;k++){if(ty>=0){nouvel(e,k,a);a=e.by1[k];}else{e.bh[k]=0;pose(e,k);}}mj_forward(e.m,e.d);}
void setcourb(int i,D k){Env&e=E[i];e.kap=k;e.tk=1<<30;}
void getobst(int i,D*o){for(int k=0;k<NB;k++){o[3*k]=E[i].by0[k];o[3*k+1]=E[i].by1[k];o[3*k+2]=E[i].bh[k];}}
void getper(int i,D*o){for(int k=0;k<6;k++)o[k]=E[i].per[k];}
void getth(int i,D*o){for(size_t k=0;k<J.size();k++)o[k]=sqrt(E[i].th[k]);}
void setpush(int i,D fx,D fy,int n){Env&e=E[i];e.push[0]=fx;e.push[1]=fy;e.pn=n;e.np=1<<30;}
void step(const float*a,float*o,float*x,float*r,int*dn,float*T,float*st,int autoreset){P->run(N,[=](int i){Env&e=E[i];sim(e,a+i*NAA,0);dn[i]=reward(e,r+i,T+i*NR);float*s=st+8*i;s[0]=e.s;s[1]=e.lat_;s[2]=e.d->qpos[2];s[3]=e.F[0];s[4]=e.F[1];s[5]=e.Fmax;s[6]=e.vmean;s[7]=e.trip/(MASS*9.81);if(dn[i]&&autoreset)reset(e);obs(e,o+i*NO,x+i*NX);});}
void logstep(int i,const float*a,float*log,float*o,float*x,float*r,int*dn,float*T){sim(E[i],a,log);dn[0]=reward(E[i],r,T);obs(E[i],o,x);}
int njoints(){return J.size();}
void tau2(int i,float*o){for(size_t k=0;k<J.size();k++){o[k]=E[i].tau[k];o[J.size()+k]=E[i].tpk[k];}}
}
extern "C" int carte(int i,double*o){Env&e=E[i];double sh=e.s+e.sh;int c0=(int)floor((sh-1.)/Cam::PAS);for(int k=0;k<125;k++){int c=c0+k,m=((c%Cam::NCE)+Cam::NCE)%Cam::NCE;o[k]=e.cam.id[m]==c?e.cam.H[m]*100:-99;}o[125]=sh-c0*Cam::PAS;o[126]=e.cam.a;o[127]=e.cam.b;o[128]=e.sh;o[129]=e.cam.bp;return 0;}
