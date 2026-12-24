#!/usr/bin/env node
// Render a deterministic HTML animation page to MP4, frame by frame (no screen recording, no dropped frames).
//
// Page contract (see assets/scene-template.html):
//   window.__ready === true      once fonts/textures/models are loaded
//   window.__seek(t)             draws the frame at t seconds
//   window.__step(dt)            optional; if present it is called with 1/fps between frames instead of __seek
//                                (for stateful simulations), after an initial __seek(from)
//
// Usage:
//   node render_page.mjs <page.html> <out.mp4> --dur <seconds> [--w 1080] [--h 1920] [--fps 30] [--from 0]
//        [--query "plan=run.json&x=1"] [--audio mix.m4a] [--crf 18] [--stills 1,12.5,30]
//   --stills writes JPEG stills <out-dir>/still-<t>.jpg at those seconds instead of a video.
//
// Needs: npm i puppeteer-core ffmpeg-static (or ffmpeg on PATH), and Chrome or Edge installed.
// Env overrides: CHROME_PATH, FFMPEG_PATH.
import puppeteer from 'puppeteer-core';
import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const args = process.argv.slice(2);
if (args.length < 2) {
  console.log('usage: node render_page.mjs <page.html> <out.mp4> --dur <s> [--w 1080 --h 1920 --fps 30 --from 0 --query q --audio a.m4a --crf 18 --stills 1,2]');
  process.exit(1);
}
const [PAGE, OUT] = args;
const opt = (k, d) => { const i = args.indexOf('--' + k); return i > 0 ? args[i + 1] : d; };
const W = +opt('w', 1080), H = +opt('h', 1920), FPS = +opt('fps', 30), FROM = +opt('from', 0);
const DUR = +opt('dur', 0), QUERY = opt('query', ''), AUDIO = opt('audio', ''), CRF = opt('crf', '18');
const STILLS = opt('stills', '');
if (!STILLS && !(DUR > 0)) { console.error('--dur is required for video output'); process.exit(1); }

function findChrome() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  const c = process.platform === 'win32'
    ? ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
       'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe']
    : process.platform === 'darwin'
      ? ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']
      : ['/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/microsoft-edge'];
  const hit = c.find(p => fs.existsSync(p));
  if (!hit) throw new Error('Chrome/Edge not found; set CHROME_PATH');
  return hit;
}
async function findFfmpeg() {
  if (process.env.FFMPEG_PATH) return process.env.FFMPEG_PATH;
  try { const m = await import('ffmpeg-static'); if (m.default && fs.existsSync(m.default)) return m.default; } catch {}
  return 'ffmpeg';
}

const FF = await findFfmpeg();
const url = 'file:///' + path.resolve(PAGE).replace(/\\/g, '/') + (QUERY ? '?' + QUERY : '');
const browser = await puppeteer.launch({
  executablePath: findChrome(), headless: true,
  userDataDir: path.join(os.tmpdir(), 'render-page-profile'),
  args: ['--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=default', `--window-size=${W},${H}`,
    '--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'],
  defaultViewport: { width: W, height: H, deviceScaleFactor: 1 },
});
const page = await browser.newPage();
page.on('pageerror', e => console.error('PAGE ERROR', e.message));
page.on('console', m => { if (m.type() === 'error') console.error('CONSOLE', m.text()); });
await page.goto(url, { waitUntil: 'networkidle0', timeout: 180000 });
await page.waitForFunction('window.__ready === true', { timeout: 180000 });
const hasStep = await page.evaluate(() => typeof window.__step === 'function');

if (STILLS) {
  const dir = path.dirname(path.resolve(OUT));
  fs.mkdirSync(dir, { recursive: true });
  for (const s of STILLS.split(',').map(Number)) {
    await page.evaluate(t => window.__seek(t), s);
    const f = path.join(dir, `still-${s.toFixed(1)}.jpg`);
    await page.screenshot({ path: f, type: 'jpeg', quality: 85 });
    console.log('still', f);
  }
  await browser.close();
  process.exit(0);
}

const silent = AUDIO ? OUT.replace(/\.mp4$/i, '') + '.silent.mp4' : OUT;
const ff = spawn(FF, ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
  '-c:v', 'libx264', '-preset', 'slow', '-crf', CRF, '-pix_fmt', 'yuv420p', '-r', String(FPS), '-movflags', '+faststart', silent],
  { stdio: ['pipe', 'inherit', 'inherit'] });
const frames = Math.round(DUR * FPS);
const t0 = Date.now();
await page.evaluate(t => window.__seek(t), FROM);
for (let f = 0; f < frames; f++) {
  if (f > 0) {
    if (hasStep) await page.evaluate(dt => window.__step(dt), 1 / FPS);
    else await page.evaluate(t => window.__seek(t), FROM + f / FPS);
  }
  const buf = await page.screenshot({ type: 'jpeg', quality: 92, optimizeForSpeed: true });
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  if (f % (FPS * 5) === 0) {
    const fps = (f + 1) / ((Date.now() - t0) / 1000);
    process.stdout.write(`frame ${f}/${frames}  ${fps.toFixed(1)} fps  eta ${((frames - f) / fps).toFixed(0)}s\n`);
  }
}
ff.stdin.end();
await new Promise(r => ff.on('close', r));
await browser.close();

if (AUDIO) {
  const r = spawnSync(FF, ['-y', '-loglevel', 'error', '-i', silent, '-i', AUDIO, '-map', '0:v', '-map', '1:a',
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], { stdio: 'inherit' });
  if (r.status !== 0) process.exit(r.status);
  fs.unlinkSync(silent);
}
console.log('done', OUT, `${frames} frames in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
