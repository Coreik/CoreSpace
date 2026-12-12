#!/usr/bin/env node
// Render a bang-motion HTML animation to MP4 (or PNG frames / GIF), frame by frame.
// The page must expose window.DURATION (seconds) and window.seek(t) that draws the frame at time t.
// Pages that only use CSS animations / Web Animations also work: they are paused and scrubbed.
//
// Usage: node render-video.js <anim.html> [out.mp4] [--fps 30] [--width 1080 --height 1920]
//        [--duration 6] [--audio track.mp3] [--scale 1] [--frames dir] [--gif] [--still 2.5] [--transparent]
const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');

let chromium;
try { ({ chromium } = require('playwright')); }
catch { console.error('Playwright is not installed (npm i -D playwright).'); process.exit(1); }

const args = process.argv.slice(2);
const flag = n => { const i = args.indexOf('--' + n); if (i < 0) return false; args.splice(i, 1); return true; };
const opt = (n, d) => { const i = args.indexOf('--' + n); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const fps = Number(opt('fps', 30));
const W = Number(opt('width', 1080)), H = Number(opt('height', 1920));
const scale = Number(opt('scale', 1));
let duration = opt('duration');
const audio = opt('audio');
const framesDir = opt('frames');
const still = opt('still');
const gif = flag('gif');
const transparent = flag('transparent'); // PNG frames with alpha (use with --frames); page/stage background must be transparent
const [input, outArg] = args;
if (!input) { console.error('Usage: node render-video.js <anim.html> [out.mp4] [--fps 30] [--width 1080 --height 1920] [--duration s] [--audio file] [--gif] [--still t]'); process.exit(1); }
const inPath = path.resolve(input);
const base = inPath.replace(/\.html?$/i, '');
const out = path.resolve(outArg || (still ? `${base}-${still}s.png` : gif ? base + '.gif' : base + '.mp4'));

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: scale });
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto('file://' + inPath, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts && document.fonts.ready);

  const info = await page.evaluate(() => ({ hasSeek: typeof window.seek === 'function', dur: window.DURATION }));
  if (!info.hasSeek) {
    // Fallback: scrub CSS / Web Animations.
    await page.evaluate(() => {
      window.seek = t => document.getAnimations().forEach(a => { a.pause(); a.currentTime = t * 1000; });
    });
  }
  duration = Number(duration || info.dur || 5);
  const seek = t => page.evaluate(async t => { await window.seek(t); await new Promise(r => requestAnimationFrame(() => r())); }, t);

  if (still) {
    await seek(Number(still));
    await page.screenshot({ path: out, omitBackground: transparent });
    console.log(`Still at ${still}s → ${out}`);
    return finish();
  }

  const total = Math.round(duration * fps);
  if (framesDir) fs.mkdirSync(framesDir, { recursive: true });

  let ff;
  if (!framesDir) {
    const ffArgs = ['-y', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-'];
    if (audio && !gif) ffArgs.push('-i', path.resolve(audio));
    if (gif) {
      ffArgs.push('-vf', `fps=${Math.min(fps, 20)},scale=${Math.min(W, 540)}:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse`);
    } else {
      ffArgs.push('-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart');
      if (audio) ffArgs.push('-c:a', 'aac', '-b:a', '192k', '-shortest');
    }
    ffArgs.push(out);
    ff = spawn('ffmpeg', ffArgs, { stdio: ['pipe', 'ignore', 'pipe'] });
    let ffErr = '';
    ff.stderr.on('data', d => { ffErr += d; });
    ff.on('close', code => { if (code) console.error('ffmpeg failed:\n' + ffErr.slice(-2000)); });
    ff.done = new Promise(r => ff.on('close', r));
  }

  for (let i = 0; i < total; i++) {
    await seek(i / fps);
    const buf = await page.screenshot({ type: 'png', omitBackground: transparent });
    if (framesDir) fs.writeFileSync(path.join(framesDir, `f${String(i).padStart(5, '0')}.png`), buf);
    else if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % fps === 0) process.stdout.write(`\r${Math.round((i / total) * 100)}%`);
  }
  process.stdout.write('\r100%\n');
  if (ff) { ff.stdin.end(); const code = await ff.done; if (code) process.exitCode = 1; }
  console.log(`${framesDir ? 'Frames in ' + path.resolve(framesDir) : 'Wrote ' + out} (${total} frames, ${duration}s @ ${fps}fps, ${W}x${H})`);
  finish();

  async function finish() {
    await browser.close();
    if (errors.length) { console.log('Page errors:\n' + errors.join('\n')); process.exitCode = 2; }
  }
})().catch(e => { console.error(e.message); process.exit(1); });
