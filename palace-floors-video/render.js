// Renders scene.html frame-by-frame to JPEGs.
// Usage: node render.js <outDir> [fps] [onlyTimesCommaSeparated]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const out = process.argv[2] || 'frames';
  const fps = Number(process.argv[3] || 30);
  const only = process.argv[4] ? process.argv[4].split(',').map(Number) : null;
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await page.goto('file://' + path.resolve(__dirname, 'scene.html'));
  await page.evaluate(async () => {
    await Promise.all([
      document.fonts.load('900 100px "Inter Display"'),
      document.fonts.load('600 30px "JetBrains Mono"'),
      document.fonts.load('700 30px "JetBrains Mono"'),
      document.fonts.load('italic 36px "Liberation Serif"'),
    ]);
  });
  const times = only || Array.from({ length: Math.round(10 * fps) }, (_, i) => i / fps);
  for (let i = 0; i < times.length; i++) {
    const t = times[i];
    const frame = only ? Math.round(t * fps) : i;
    const data = await page.evaluate(([t, f]) => { draw(t, f); return document.getElementById('c').toDataURL('image/jpeg', 0.95); }, [t, frame]);
    const name = only ? `t${t.toFixed(2)}.jpg` : `f${String(i).padStart(4, '0')}.jpg`;
    fs.writeFileSync(path.join(out, name), Buffer.from(data.split(',')[1], 'base64'));
  }
  const sync = await page.evaluate(() => window.SYNC);
  fs.writeFileSync(path.join(out, 'sync.json'), JSON.stringify(sync));
  await browser.close();
})();
