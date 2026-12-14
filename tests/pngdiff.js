// pngdiff.js: compares pairs of same-size PNGs in headless Chrome (no image library needed). render_test.py runs it.
//   node pngdiff.js <job.json>    job: {"playwright": "<playwright-core dir>", "chrome": "", "pairs": [[a, b], ...]}
// Prints a JSON list, one entry per pair:
//   box: each image's drawn area [left, top, right, bottom] (alpha > 16); shift: the largest move of an edge, px
//   diffPct: % of the drawn pixels whose premultiplied colour differs by more than 48 of 255 (a difference you see)
//   mean: the mean difference over the drawn pixels, of 255
'use strict';
const fs = require('fs');
const job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const { chromium } = require(job.playwright);
const url = (p) => 'data:image/png;base64,' + fs.readFileSync(p).toString('base64');

(async () => {
  const launch = { headless: true, args: ['--force-color-profile=srgb'] };
  if (job.chrome) launch.executablePath = job.chrome; else launch.channel = 'chrome';
  const browser = await chromium.launch(launch);
  const page = await browser.newPage();
  const out = [];
  for (const [a, b] of job.pairs) {
    out.push(await page.evaluate(async ([ua, ub]) => {
      const load = async (u) => { const i = new Image(); i.src = u; await i.decode(); return i; };
      const [ia, ib] = [await load(ua), await load(ub)];
      if (ia.width !== ib.width || ia.height !== ib.height) {
        return { shift: 1e9, diffPct: 100, mean: 255, line: `sizes differ: ${ia.width}x${ia.height} vs ${ib.width}x${ib.height}` };
      }
      const W = ia.width, H = ia.height;
      const px = (img) => {
        const c = new OffscreenCanvas(W, H), x = c.getContext('2d', { colorSpace: 'srgb' });
        x.drawImage(img, 0, 0);
        return x.getImageData(0, 0, W, H).data;
      };
      const [A, B] = [px(ia), px(ib)];
      const box = (D) => {
        let l = W, t = H, r = -1, bt = -1;
        for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
          if (D[(y * W + x) * 4 + 3] > 16) { if (x < l) l = x; if (x > r) r = x; if (y < t) t = y; if (y > bt) bt = y; }
        }
        return r < 0 ? null : [l, t, r, bt];
      };
      const ba = box(A), bb = box(B);
      if (!ba || !bb) return { shift: ba || bb ? 1e9 : 0, diffPct: ba || bb ? 100 : 0, mean: 0, line: `empty: ${!ba} / ${!bb}` };
      const shift = Math.max(...ba.map((v, i) => Math.abs(v - bb[i])));
      let n = 0, bad = 0, sum = 0;
      for (let i = 0; i < A.length; i += 4) {
        const aa = A[i + 3], ab = B[i + 3];
        if (aa <= 16 && ab <= 16) continue;
        n++;
        let d = Math.abs(aa - ab);
        for (let k = 0; k < 3; k++) d = Math.max(d, Math.abs(A[i + k] * aa - B[i + k] * ab) / 255);
        sum += d;
        if (d > 48) bad++;
      }
      const diffPct = 100 * bad / n, mean = sum / n;
      return { box: [ba, bb], shift, diffPct, mean,
               line: `edges ±${shift} px, clear differences ${diffPct.toFixed(2)}% of ${n} drawn px, mean ${mean.toFixed(1)}  ` +
                     `[${ba}] vs [${bb}]` };
    }, [url(a), url(b)]));
  }
  await browser.close();
  console.log(JSON.stringify(out));
})().catch((e) => { console.error(String(e && e.message || e)); process.exit(1); });
