// snap.js: a screenshot of a local HTML page, in headless Chrome (through playwright-core), the same on a Mac and on
// Windows. studies.py (a study's abstract card) and report.py (the research report) run it; don't call it by hand.
// Not for websites: PubMed, Europe PMC, the Ad Library and Creative Center block headless Chrome, and research never
// works around a bot check. Pages on the web are read in the student's own Chrome, through Claude in Chrome.
//
//   node snap.js <job.json>
//
// job.json (written by the Python script):
//   {"playwright": "<folder of playwright-core>", "chrome": "" (or an executable path),
//    "url": "file:///…", "out": "/abs.png",
//    "width": 1100, "height": 900, "scale": 1, "wait_ms": 0,
//    "selectors": ["#heading", "#abstract"]   optional: the shot is the box around all of them (else the viewport,
//                                              or the whole page with "full": true)
//    "hide": ["#cookie-banner"]}               optional: hidden before the shot
// It prints one JSON line: {"ok": true}.
'use strict';
const fs = require('fs');

const job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const { chromium } = require(job.playwright);

(async () => {
  const opts = { headless: true };
  if (job.chrome) opts.executablePath = job.chrome; else opts.channel = 'chrome';
  const browser = await chromium.launch(opts);
  try {
    const page = await browser.newPage({
      viewport: { width: job.width || 1100, height: job.height || 900 },
      deviceScaleFactor: job.scale || 1,
      locale: 'en-US',
    });
    await page.goto(job.url, { waitUntil: 'load', timeout: 60000 });
    if (job.wait_ms) await page.waitForTimeout(job.wait_ms);
    if (job.hide && job.hide.length) {
      await page.addStyleTag({ content: job.hide.map((s) => `${s}{display:none !important}`).join('\n') });
    }
    if (job.selectors && job.selectors.length) {
      const boxes = [];
      for (const sel of job.selectors) {
        const el = page.locator(sel).first();
        if (await el.count()) {
          await el.scrollIntoViewIfNeeded();
          const b = await el.evaluate((e) => {
            const r = e.getBoundingClientRect();
            return { x: r.left + window.scrollX, y: r.top + window.scrollY, w: r.width, h: r.height };
          });
          if (b.w > 0 && b.h > 0) boxes.push(b);
        }
      }
      if (!boxes.length) throw new Error(`nothing on the page matches ${job.selectors.join(', ')}`);
      const pad = 16;
      const x = Math.max(0, Math.min(...boxes.map((b) => b.x)) - pad);
      const y = Math.max(0, Math.min(...boxes.map((b) => b.y)) - pad);
      const r = Math.max(...boxes.map((b) => b.x + b.w)) + pad;
      const bottom = Math.max(...boxes.map((b) => b.y + b.h)) + pad;
      await page.screenshot({ path: job.out, fullPage: true, clip: { x, y, width: r - x, height: bottom - y } });
    } else {
      await page.screenshot({ path: job.out, fullPage: !!job.full });
    }
    console.log(JSON.stringify({ ok: true }));
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(String((e && e.message) || e));
  process.exit(1);
});
