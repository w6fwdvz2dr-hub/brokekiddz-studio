// Uso: node render.js <cartella con index.html+node_modules> <out_dir> <frames> [w h] ; serve con python http.server sulla porta 8765
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [dir, out, N, w = 1080, h = 1920, extra = ''] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h } });
  p.on('console', m => console.log('page:', m.text())); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto(`http://127.0.0.1:8765/index.html?w=${w}&h=${h}${extra}`);
  await p.waitForFunction('window.ready === true', null, { timeout: 120000 });
  for (let i = 0; i < +N; i++) {
    const url = await p.evaluate(t => window.renderFrame(t), i / +N);
    fs.writeFileSync(`${out}/f_${String(i).padStart(4, '0')}.png`, Buffer.from(url.split(',')[1], 'base64'));
    if (i % 30 === 0) console.log('frame', i);
  }
  await b.close();
})();
