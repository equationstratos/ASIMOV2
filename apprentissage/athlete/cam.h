// Caméra de profondeur de tête (classe RealSense D435i : 87° x 58°, base 50 mm, 30 images/s), inclinée de 35°, et carte du relief.
// Chaque rayon est lancé contre la piste et les obstacles ; erreur stéréo en z², erreur d'assiette, pixels perdus, retard, zone aveugle aux pieds.
struct Cam{
  static const int NCE=160,NL=96,NQ=6;static constexpr D PAS=.04,INC=35*M_PI/180,FOV=58*M_PI/180;
  float H[NCE];int id[NCE],nv[NCE];struct Im{int n;int t;int c[NCE];float h[NCE];}Q[NQ];
  D tf,a,b,bp,bz;int ret,ni,rej;
  void zero(Env&e,D k);
  void image(Env&e,D s0,D z0,D ds0,D dz0,const D*R,int t,D sh);
  void fusion(int t){for(auto&q:Q)if(q.n>0&&t>=q.t){for(int i=0;i<q.n;i++){int c=q.c[i],m=((c%NCE)+NCE)%NCE;if(id[m]==c){H[m]+=.5f*(q.h[i]-H[m]);nv[m]++;}else{id[m]=c;H[m]=q.h[i];nv[m]=1;}}q.n=0;}}
  // deux prochains obstacles lus sur la carte ; sh : position estimée
  void lire(D sh,D*o){for(int z=0;z<2;z++){o[3*z]=o[3*z+1]=4;o[3*z+2]=0;}int c0=(int)floor((sh-1.)/PAS),c1=(int)floor((sh+4)/PAS);int n=0,deb=0,fin=0;bool in=false;D hm=0;auto val=[&](int c){int m=((c%NCE)+NCE)%NCE;return id[m]==c&&(nv[m]>1||H[m]>.06)?(D)H[m]:0.;};
    D g0=0;{static thread_local float tr[NCE];int k=0;for(int c=c0;c<=c1;c++){int m=((c%NCE)+NCE)%NCE;if(id[m]==c)tr[k++]=H[m];}if(k>20){std::nth_element(tr,tr+k/2,tr+k);if(fabs(tr[k/2])<.032)g0=tr[k/2];}}
    auto clos=[&]{in=false;while(deb<fin&&val(deb)<.5*hm)deb++;while(fin>deb&&val(fin)<.5*hm)fin--;D A=(deb+.5)*PAS-sh,B=(fin+.5)*PAS-sh;if(B-A<.06){A-=.03;B+=.03;}if(B>-.45&&n<2){o[3*n]=A;o[3*n+1]=std::min(4.,B);o[3*n+2]=hm;n++;}};
    for(int c=c0;c<=c1&&n<2;c++){D x=c*PAS-sh,h=val(c);bool oc=h-std::max(0.,g0)>.027+.006*std::max(0.,x-1.5);if(oc){if(!in){in=true;deb=c;hm=0;}fin=c;hm=std::max(hm,h);}else if(in&&c-fin>2)clos();}
    if(in&&n<2)clos();}
};
