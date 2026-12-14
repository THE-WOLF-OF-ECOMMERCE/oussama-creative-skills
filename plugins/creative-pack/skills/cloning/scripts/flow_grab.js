// Fetch a finished tile straight from the open Flow project when flow-mcp hangs on its download step
// (the tile is finished and renamed in Flow, but flow_wait keeps saying "running").
// Usage: node flow_grab.js "<tile title, e.g. c7-broll-scene-02>" <out path>
//   video tiles -> the mp4 Flow serves (360p original); image tiles -> full size (=s0, usually 1024 px).
// Talks to Flow's own Chrome on 127.0.0.1:9333 with the page's session; reads only, never clicks.
// flow-mcp's folder: FLOW_MCP_DIR, or ~/flow-mcp by default.
const os = require('os');
const path = require('path');
const fs = require('fs');
const FLOW_MCP_DIR = process.env.FLOW_MCP_DIR || path.join(os.homedir(), 'flow-mcp');   // os.homedir(): Mac and Windows
const { chromium } = require(path.join(FLOW_MCP_DIR, 'node_modules', 'playwright-core'));
(async () => {
  const [title, out] = process.argv.slice(2);
  const b = await chromium.connectOverCDP('http://127.0.0.1:9333');
  let page;
  for (const c of b.contexts()) for (const p of c.pages()) if (p.url().includes('flow.google.com/project')) page = p;
  if (!page) { console.log('no Flow project tab open'); process.exit(1); }
  const src = await page.evaluate((n) => {
    const t = [...document.querySelectorAll('flow-grid-tile-container')].find(t => t.getAttribute('aria-label') === n);
    if (!t) return null;
    const v = t.querySelector('video'), i = t.querySelector('img');
    return v ? v.src : i ? i.src.replace(/=s\d+-rw$/, '=s0') : null;
  }, title);
  if (!src) { console.log('tile not found:', title); process.exit(1); }
  const r = await page.context().request.get(src);
  console.log('status', r.status(), r.headers()['content-type']);
  fs.writeFileSync(out, await r.body());
  console.log('saved', out);
  process.exit(0);
})().catch(e => { console.error(e.message.split('\n')[0]); process.exit(1); });
