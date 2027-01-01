import {chromium} from 'playwright-core';import fs from 'fs';import http from 'http';
const s=http.createServer((q,a)=>{const p='.'+q.url.split('?')[0];if(!fs.existsSync(p)){a.writeHead(404);return a.end()}a.writeHead(200,{'content-type':p.endsWith('js')?'text/javascript':p.endsWith('html')?'text/html':'application/json'});a.end(fs.readFileSync(p))}).listen(8123);
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage();p.on('console',m=>console.log(m.text().slice(0,300)));p.on('pageerror',e=>console.log(e.message));
await p.goto('http://localhost:8123/scene.html');await p.waitForFunction('window.ready',null,{timeout:60000});
const S=1.75/1.2532;
const J={compare:[[['stand',false,1,0,-.62,-.15],['stand',true,S,0,.42,-.15]],[6.2,-.1,1.25],[0,-.05,.88],1500,1300,20],
 action:[[['action',true,S,0,0,-.35]],[4.6,1.4,1.35],[0,0,.88],1100,1400,25],
 bust:[[['action',true,S,0,0,-.35]],[2.5,.9,1.75],[-.02,0,1.35],1300,1100,26]};
for(const k of (process.argv[2]||'compare,action,bust').split(',')){const o=await p.evaluate(a=>shot(...a),J[k]);console.log(k,o.hs,'aire rouge m2 (echelle 1)',o.area);fs.writeFileSync(k+'.jpg',Buffer.from(o.url.split(',')[1],'base64'))}
await b.close();s.close();
