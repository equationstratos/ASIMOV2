// essai hors écran : node tour.mjs secondes type hauteur vitesse indice [couloir]
import fs from"fs";import charge from"./node_modules/@mujoco/mujoco/mujoco.js";const{Robot,prepare,cerveau,pose}=await import("./site/robot.js");
const[,,T,ty,h,v,i,c=4]=process.argv;const mj=await charge(),x=JSON.parse(fs.readFileSync("site/robot.xml.json")).xml,g=JSON.parse(fs.readFileSync("site/generations.json"));prepare(mj,x);pose(ty,+h);
const G=g.liste[+i],r=new Robot(cerveau(G),+c);r.v=+v;let m=0;const t=performance.now();for(let k=0;k<T*50&&!r.ko;k++){r.pas();m=Math.max(m,Math.abs(r.lat))}
console.log(G.nom,ty,h,"v",v,":",r.s.toFixed(1),"m en",r.t.toFixed(1),"s, tours",r.tours,"écart max",m.toFixed(2),"tombé",r.ko,"vol",r.air.toFixed(2),"v",r.vm.toFixed(2),"chaleur",r.chaud.toFixed(2),r.mot,"calcul",((performance.now()-t)/1000).toFixed(1),"s");
