// node capture.js <html> <outDir> <fps> <workers> <frame,frame,...|@listfile>
// Each worker renders a contiguous block of frames so scene layers are built once per scene.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [html, outDir, fps, workers, listArg] = process.argv.slice(2);
const list = listArg.startsWith('@') ? fs.readFileSync(listArg.slice(1), 'utf8') : listArg;
const frames = list.split(',').map(Number);
(async () => {
  const browser = await chromium.launch();
  const W = Math.min(Number(workers), frames.length), per = Math.ceil(frames.length / W);
  await Promise.all([...Array(W).keys()].map(async w => {
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
    page.on('pageerror', e => console.error('pageerror', e.message));
    page.on('console', m => { if (m.type() === 'error') console.error('console', m.text()); });
    await page.goto('file://' + html + '?render');
    await page.evaluate('window.ready');
    for (const f of frames.slice(w * per, (w + 1) * per)) {
      const data = await page.evaluate(t => (render(t), document.getElementById('c').toDataURL('image/jpeg', 0.93)), f / Number(fps));
      fs.writeFileSync(path.join(outDir, String(f).padStart(5, '0') + '.jpg'), Buffer.from(data.split(',')[1], 'base64'));
      if (f % 300 === 0) console.log('frame', f);
    }
  }));
  await browser.close();
})();
