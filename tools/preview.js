#!/usr/bin/env node
/* Minimal Chrome DevTools Protocol screenshot helper (no npm deps).
 * Usage: node preview.js <url> <out.png> [width] [height] [full]
 */
const fs = require('fs');
const path = require('path');

const url = process.argv[2] || 'http://127.0.0.1:8765/';
const out = path.resolve(process.argv[3] || '.preview/shot.png');
const width = parseInt(process.argv[4] || '1440', 10);
const height = parseInt(process.argv[5] || '1000', 10);
const full = process.argv[6] === 'full';

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function getJson(endpoint) {
  const res = await fetch(`http://127.0.0.1:9222${endpoint}`);
  return res.json();
}

class CDP {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.id = 0;
    this.pending = new Map();
    this.events = new Map();
    this.ready = new Promise((resolve, reject) => {
      this.ws.addEventListener('open', resolve);
      this.ws.addEventListener('error', reject);
    });
    this.ws.addEventListener('message', (event) => {
      const msg = JSON.parse(event.data);
      if (msg.id) {
        const pending = this.pending.get(msg.id);
        if (pending) {
          this.pending.delete(msg.id);
          if (msg.error) pending.reject(new Error(JSON.stringify(msg.error)));
          else pending.resolve(msg.result);
        }
      } else if (msg.method) {
        const handlers = this.events.get(msg.method) || [];
        handlers.forEach((fn) => fn(msg.params));
      }
    });
  }

  on(method, fn) {
    if (!this.events.has(method)) this.events.set(method, []);
    this.events.get(method).push(fn);
  }

  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
}

(async () => {
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const version = await getJson('/json/version');
  const cdp = new CDP(version.webSocketDebuggerUrl);
  await cdp.ready;

  const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });

  const send = (method, params = {}) =>
    new Promise((resolve, reject) => {
      const id = ++cdp.id;
      cdp.pending.set(id, { resolve, reject });
      cdp.ws.send(JSON.stringify({ id, method, params, sessionId }));
    });

  const consoleErrors = [];
  cdp.on('Runtime.exceptionThrown', (params) => {
    consoleErrors.push(params.exceptionDetails.text + ' ' + (params.exceptionDetails.exception?.description || ''));
  });
  cdp.on('Runtime.consoleAPICalled', (params) => {
    if (params.type === 'error') consoleErrors.push(params.args.map((a) => a.value || a.description).join(' '));
  });

  await send('Page.enable');
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', {
    width,
    height,
    deviceScaleFactor: 1,
    mobile: width < 700,
  });

  await send('Page.navigate', { url });
  await delay(2200);

  const info = await send('Runtime.evaluate', {
    expression: `JSON.stringify({
      title: document.title,
      loaded: document.body.className,
      loader: getComputedStyle(document.querySelector('.loader')).opacity,
      height: document.documentElement.scrollHeight,
      width: document.documentElement.scrollWidth,
      heroTitle: document.querySelector('.hero-title .main') ? getComputedStyle(document.querySelector('.hero-title .main')).opacity : 'n/a',
      errors: window.__errors || []
    })`,
    returnByValue: true,
  });
  console.log(info.result.value);

  await send('Runtime.evaluate', {
    expression: `document.body.classList.add('is-loaded'); document.querySelectorAll('.reveal').forEach(el => el.classList.add('is-visible'));` +
      (process.env.THEME === 'night' ? ` document.documentElement.setAttribute('data-theme','night');` : ''),
  });
  await send('Runtime.evaluate', {
    expression: `(async () => {
      const step = Math.max(400, window.innerHeight * 0.75);
      for (let y = 0; y < document.documentElement.scrollHeight; y += step) {
        window.scrollTo(0, y);
        await new Promise(r => setTimeout(r, 90));
      }
      await new Promise(r => setTimeout(r, 350));
      window.scrollTo(0, 0);
      await new Promise(r => setTimeout(r, 250));
    })()`,
    awaitPromise: true,
  });
  await delay(900);

  const dimensions = await send('Runtime.evaluate', {
    expression: `JSON.stringify({ h: document.documentElement.scrollHeight, w: document.documentElement.scrollWidth })`,
    returnByValue: true,
  });
  const dims = JSON.parse(dimensions.result.value);

  const params = {
    format: 'png',
    captureBeyondViewport: full,
    fromSurface: true,
  };
  if (full) {
    params.clip = { x: 0, y: 0, width, height: dims.h, scale: 1 };
  }

  const shot = await send('Page.captureScreenshot', params);
  fs.writeFileSync(out, Buffer.from(shot.data, 'base64'));
  console.log(`wrote ${out} (${width}x${full ? dims.h : height})`);
  if (consoleErrors.length) console.log('CONSOLE ERRORS:\n' + consoleErrors.join('\n'));
  await cdp.send('Target.closeTarget', { targetId });
  process.exit(0);
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
