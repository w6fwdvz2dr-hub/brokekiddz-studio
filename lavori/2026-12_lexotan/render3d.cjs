// node render3d.cjs bundle.js font.ttf cues.json cartella da a
const {chromium}=require('playwright'),fs=require('fs');const [,,B,F,C,O,a,b]=process.argv;
(async()=>{fs.mkdirSync(O,{recursive:true});const n0=Math.round(a*25),n1=Math.round(b*25),N=3;
 const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 await Promise.all([...Array(N).keys()].map(async j=>{const p=await br.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log(m.text()));
  await p.setContent('<body style="margin:0"></body>');await p.addScriptTag({path:B});
  await p.evaluate(([f,c,q])=>window.init(f,c,q),[fs.readFileSync(F).toString('base64'),JSON.parse(fs.readFileSync(C)),!!process.env.PIATTO]);
  for(let n=n0+j;n<n1;n+=N)fs.writeFileSync(`${O}/${String(n).padStart(5,'0')}.png`,Buffer.from(await p.evaluate(t=>window.shot(t),n/25),'base64'))}));
 await br.close();console.log('fatti',n1-n0)})();
