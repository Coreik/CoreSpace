#!/usr/bin/env node
// Render an SVG (or HTML) file to PNG so the drawing can be inspected.
// Usage: node render.js <input.svg|.html> [output.png] [--scale 2] [--width W --height H]
const path = require('path');
const fs = require('fs');

let chromium;
try { ({ chromium } = require('playwright')); }
catch { console.error('Playwright is not installed. Install it (npm i -D playwright) or view the SVG in a browser.'); process.exit(1); }

const args = process.argv.slice(2);
const opt = (name, dflt) => { const i = args.indexOf('--' + name); if (i < 0) return dflt; const v = args[i + 1]; args.splice(i, 2); return v; };
const scale = Number(opt('scale', 2));
let width = opt('width'), height = opt('height');
const [input, outArg] = args;
if (!input) { console.error('Usage: node render.js <input.svg|.html> [output.png] [--scale 2] [--width W --height H]'); process.exit(1); }
const inPath = path.resolve(input);
const out = path.resolve(outArg || inPath.replace(/\.(svg|html?)$/i, '') + '.png');
const src = fs.readFileSync(inPath, 'utf8');

if (/\.svg$/i.test(inPath) && (!width || !height)) {
  const vb = src.match(/viewBox\s*=\s*["']\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)/);
  const w = src.match(/<svg[^>]*\swidth\s*=\s*["']([\d.]+)/), h = src.match(/<svg[^>]*\sheight\s*=\s*["']([\d.]+)/);
  width = width || (w && w[1]) || (vb && vb[1]) || 1200;
  height = height || (h && h[1]) || (vb && vb[2]) || 800;
}
width = Number(width || 1200); height = Number(height || 800);

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: Math.ceil(width), height: Math.ceil(height) }, deviceScaleFactor: scale });
  const errors = [];
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', e => errors.push(String(e)));
  if (/\.svg$/i.test(inPath)) {
    await page.setContent(`<!DOCTYPE html><html><head><style>html,body{margin:0;padding:0;background:#fff}svg{display:block;width:${width}px;height:${height}px}</style></head><body>${src}</body></html>`, { waitUntil: 'networkidle' });
  } else {
    await page.goto('file://' + inPath, { waitUntil: 'networkidle' });
  }
  await page.waitForTimeout(300);
  await page.screenshot({ path: out, fullPage: !/\.svg$/i.test(inPath) });
  await browser.close();
  console.log(`Rendered ${out} (${width}x${height} @${scale}x)`);
  if (errors.length) { console.log('Console errors:\n' + errors.join('\n')); process.exitCode = 2; }
})().catch(e => { console.error(e.message); process.exit(1); });
