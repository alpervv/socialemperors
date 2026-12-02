const { chromium } = require('/home/ibrahimnfy/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => { const b = await chromium.launch({ executablePath: '/home/ibrahimnfy/.cache/ms-playwright/chromium-1234/chrome-linux64/chrome' });
 for (const scheme of ['light','dark']) { const p = await b.newPage({ viewport: { width: 1280, height: 900 }, colorScheme: scheme });
 const errs=[]; p.on('pageerror', e=>errs.push(e.message)); p.on('console', m=>{ if(m.type()==='error') errs.push(m.text()); });
 await p.goto('file://' + process.argv[2]); await p.screenshot({ path: process.argv[3] + '_' + scheme + '.png', fullPage: true }); console.log(scheme, errs); }
 await b.close(); })();
