// node render3d.cjs bundle.js font.ttf cues.json cartella (rende solo i fotogrammi con parole)
const {chromium}=require('playwright'),fs=require('fs');const [,,B,F,C,O,a,b]=process.argv;
(async()=>{fs.mkdirSync(O,{recursive:true});const cu=JSON.parse(fs.readFileSync(C)),fr=[];for(let n=0;n<1825;n++)if(cu.some(c=>n/25>c.t-.2&&n/25<c.end))fr.push(n);const N=3;
 const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 await Promise.all([...Array(N).keys()].map(async j=>{const p=await br.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log(m.text()));
  await p.setContent('<body style="margin:0"></body>');await p.addScriptTag({path:B});
  await p.evaluate(([f,c,q])=>window.init(f,c,q),[fs.readFileSync(F).toString('base64'),JSON.parse(fs.readFileSync(C)),!!process.env.PIATTO]);
  for(let k=j,n;(n=fr[k])!==undefined;k+=N)fs.writeFileSync(`${O}/${String(n).padStart(5,'0')}.png`,Buffer.from(await p.evaluate(t=>window.shot(t),n/25),'base64'))}));
 await br.close();console.log('fatti',fr.length)})();
