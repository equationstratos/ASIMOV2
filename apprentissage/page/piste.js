// Piste de 400 m : lignes droites de 84,39 m, virages de 36,5 m, huit couloirs de 1,22 m, sens inverse des aiguilles d'une montre.
export const LD=84.39,RC=36.5,CL=1.22,NC=8;const H=LD/2,PI=Math.PI;
export const rayon=c=>RC+.3+CL*(c-1)+.31,tour=c=>2*LD+2*PI*rayon(c);
// abscisse s d'un couloir de rayon r → position et cap (0 = vers -y, positif vers la gauche)
export function point(s,r,l=0){const T=2*LD+2*PI*r;s=((s%T)+T)%T;let g=r-l;if(s<LD)return[-g,H-s,0];s-=LD;if(s<PI*r){const a=s/r;return[-g*Math.cos(a),-H-g*Math.sin(a),a]}s-=PI*r;if(s<LD)return[g,-H+s,PI];const a=(s-LD)/r;return[g*Math.cos(a),H+g*Math.sin(a),PI+a]}
// position → abscisse, écart (positif à gauche), cap, courbure
export function projette(x,y,r){if(y>=-H&&y<=H)return x<0?[H-y,r+x,0,0]:[LD+PI*r+y+H,r-x,PI,0];const g=Math.hypot(x,Math.abs(y)-H);
  if(y<-H){const a=Math.atan2(-H-y,-x);return[LD+a*r,r-g,a,1/r]}const a=Math.atan2(y-H,x);return[2*LD+PI*r+a*r,r-g,PI+a,1/r]}
// obstacles : [début, fin, hauteur] le long de chaque ligne droite
export function parcours(t,h){const o=[];if(t==="haies")for(let a=10;a<=LD-10;a+=8)o.push([a,a+.06,h]);if(t==="marches")for(let a=9;a<=LD-10;a+=8.5)o.push([a,a+2.5,h]);if(t==="planches")for(let a=8;a<=LD-8;a+=1.7)o.push([a,a+.4,h]);return o}
export function xmlObstacles(o){const x0=RC+.1,x1=RC+.3+CL*NC+.1,w=(x1-x0)/2,c=(x0+x1)/2;let s="";for(const[a,b,h]of o)for(const q of[-1,1])s+=`<geom type="box" size="${w} ${(b-a)/2} ${h/2+.1}" pos="${q*c} ${q<0?H-(a+b)/2:-H+(a+b)/2} ${h/2-.1}" contype="4" conaffinity="1" friction=".8 .01 .001" solref=".024 .35"/>`;return s}
