// Renders scene.html frame by frame and encodes a 1080x1920 MP4 with ffmpeg.
// Usage:
//   node render.js                    -> out/corebath-problem-package-ad.mp4 (+ audio if out/sfx.wav exists)
//   node render.js --stills 0.5,2.2   -> out/still-<t>.png for quick checks
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const FPS = 25;
const DURATION = 10.0;
const here = __dirname;
const out = path.join(here, 'out');
fs.mkdirSync(out, { recursive: true });

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(here, 'scene.html'));
  await page.evaluate(() => document.fonts.ready);
  const scene = await page.$('#scene');

  const stillsArg = process.argv.indexOf('--stills');
  if (stillsArg > -1) {
    for (const t of process.argv[stillsArg + 1].split(',').map(Number)) {
      await page.evaluate(t => window.setTime(t), t);
      await scene.screenshot({ path: path.join(out, `still-${t}.png`) });
    }
    await browser.close();
    return;
  }

  const mp4 = path.join(out, 'corebath-problem-package-ad.mp4');
  const sfx = path.join(out, 'sfx.wav');
  const args = ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-'];
  if (fs.existsSync(sfx)) args.push('-i', sfx);
  args.push('-vf', 'noise=alls=2:allf=t,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
            '-r', String(FPS), '-movflags', '+faststart');
  if (fs.existsSync(sfx)) args.push('-c:a', 'aac', '-b:a', '160k', '-shortest');
  args.push(mp4);
  const ff = spawn('ffmpeg', args, { stdio: ['pipe', 'inherit', 'inherit'] });

  const frames = Math.round(DURATION * FPS);
  for (let f = 0; f < frames; f++) {
    await page.evaluate(t => window.setTime(t), f / FPS);
    const buf = await scene.screenshot({ type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('wrote', mp4);
})();
