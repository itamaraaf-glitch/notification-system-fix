const { chromium } = require('playwright');
(async () => {
  const [src, out, scale] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: Number(scale) });
  await p.goto('file://' + src);
  await (await p.$('#d')).screenshot({ path: out });
  await b.close();
})();
