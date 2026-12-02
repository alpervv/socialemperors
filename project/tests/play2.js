const { chromium } = require('/home/ibrahimnfy/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
const [name, out, waitS] = [process.argv[2], process.argv[3], Number(process.argv[4]||60)];
(async () => {
  const b = await chromium.launch({ executablePath: '/home/ibrahimnfy/.cache/ms-playwright/chromium-1234/chrome-linux64/chrome', headless: true, args: ['--use-gl=swiftshader','--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1100, height: 800 } });
  const reqs = {}; const errs = [];
  p.on('response', r => { const u = new URL(r.url()); if (u.host.includes('127.0.0.1')) { const k = u.pathname.replace(/.*srvempires\//,'API:').slice(0,90) + ' ' + r.status(); if (k.startsWith('API:') || r.status() >= 400) reqs[k] = (reqs[k]||0)+1; } });
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0,200)); });
  p.on('pageerror', e => errs.push('PAGEERR ' + e.message.slice(0,200)));
  await p.goto('http://127.0.0.1:5050/reg');
  await p.fill('#playername', name);
  await p.selectOption('#RUNNER', 'RUFFLE');
  await p.selectOption('#GAMEVERSION', process.argv[5] || 'SocialEmpires1.4.07sec_fixed.swf');
  await Promise.all([p.waitForNavigation(), p.click('button[type=submit]')]);
  console.log('URL after register:', p.url());
  for (let t = 15; t <= waitS; t += 15) { await p.waitForTimeout(15000); await p.mouse.click(701, 350); await p.screenshot({ path: `${out}_${t}s.png` }); }
  console.log('requests:', JSON.stringify(reqs, null, 1));
  console.log('errors:', errs.slice(0, 15));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
