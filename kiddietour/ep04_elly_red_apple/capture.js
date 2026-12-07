// node capture.js <html> <outDir> <fps> <workers> <frame,frame,...>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [html, outDir, fps, workers, list] = process.argv.slice(2);
const frames = list.split(',').map(Number);
(async () => {
  const browser = await chromium.launch();
  const W = Number(workers);
  await Promise.all([...Array(W).keys()].map(async w => {
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
    page.on('pageerror', e => console.error('pageerror', e.message));
    await page.goto('file://' + html + '?render');
    await page.evaluate('window.ready');
    for (let i = w; i < frames.length; i += W) {
      const f = frames[i];
      const data = await page.evaluate(t => (render(t), document.getElementById('c').toDataURL('image/jpeg', 0.95)), f / Number(fps));
      fs.writeFileSync(path.join(outDir, String(f).padStart(5, '0') + '.jpg'), Buffer.from(data.split(',')[1], 'base64'));
      if (f % 150 === 0) console.log('frame', f);
    }
  }));
  await browser.close();
})();
