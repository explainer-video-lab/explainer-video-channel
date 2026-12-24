#!/usr/bin/env node
// Screenshot a static HTML file at an exact size: thumbnails, playlist covers, avatars, banners.
// Waits for web fonts and images first. JPEG output uses quality 92.
// Usage: node html_shot.mjs <page.html> <out.png|out.jpg> [w=1280] [h=720]
// Needs: npm i puppeteer-core, and Chrome or Edge installed (CHROME_PATH to override).
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const [HTML, OUT, W = 1280, H = 720] = process.argv.slice(2);
if (!HTML || !OUT) { console.log('usage: node html_shot.mjs <page.html> <out.png|out.jpg> [w=1280] [h=720]'); process.exit(1); }

const candidates = process.platform === 'win32'
  ? ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe']
  : process.platform === 'darwin'
    ? ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']
    : ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'];
const exe = process.env.CHROME_PATH || candidates.find(p => fs.existsSync(p));
if (!exe) { console.error('Chrome/Edge not found; set CHROME_PATH'); process.exit(1); }

const browser = await puppeteer.launch({
  executablePath: exe, headless: true,
  userDataDir: path.join(os.tmpdir(), 'html-shot-profile'),
  args: [`--window-size=${W},${H}`, '--allow-file-access-from-files'],
  defaultViewport: { width: +W, height: +H, deviceScaleFactor: 1 },
});
const page = await browser.newPage();
page.on('pageerror', e => console.error('PAGE ERROR', e.message));
await page.goto('file:///' + path.resolve(HTML).replace(/\\/g, '/'), { waitUntil: 'networkidle0', timeout: 60000 });
await page.evaluate(async () => {
  await document.fonts.ready;
  await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
});
const jpg = /\.jpe?g$/i.test(OUT);
await page.screenshot({ path: OUT, type: jpg ? 'jpeg' : 'png', ...(jpg ? { quality: 92 } : {}) });
await browser.close();
console.log('shot', OUT, `${W}x${H}`);
