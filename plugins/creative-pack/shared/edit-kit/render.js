// render.js: the pack's overlay renderer. Headless Chrome (through playwright-core) draws the Arabic overlays as
// transparent PNGs, the same on a Mac and on Windows. render.py runs it; don't call it by hand.
//
//   node render.js <job.json>
//
// job.json (written by render.py):
//   {"font": {"path": "...", "ascent": 1.0, "descent": 0.25, "gap": 0.0},   the font's own metrics, in em
//    "icons": "<edit-kit>/icons", "chrome": "" (or an executable path),
//    "emoji": null (or the emoji font file: Noto Color Emoji on Windows, loaded before the system's emoji fonts),
//    "sections": [{"kind": "layers"|"caption"|"cta", "out": "/abs.png", "W": 1080, "H": 1920, ...}]}
//
// The font file is read into memory and handed to Chrome as data. It is never written anywhere: its licence forbids
// making it extractable (Thmanyah Sans).
// The geometry follows the Swift renderers it replaces (lp2.swift, caption.swift, cta.swift): AppKit's text box,
// its shadows (blur b = a Gaussian of sigma b/2) and its faux bold (Regular cut + a stroke of 5% of the size).
'use strict';
const fs = require('fs');
const path = require('path');

const job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const { chromium } = require(job.playwright);

const MIME = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif' };
const images = new Map();
function dataUrl(p) {
  if (!images.has(p)) {
    const mime = MIME[path.extname(p).toLowerCase()];
    if (!mime) throw new Error(`image type not supported: ${p}`);
    images.set(p, `data:${mime};base64,` + fs.readFileSync(p).toString('base64'));
  }
  return images.get(p);
}
function icon(name) {
  const svg = fs.readFileSync(path.join(job.icons, name + '.svg'), 'utf8');
  return svg.match(/<path d="([^"]+)"/)[1];
}
const ICONS = { cart: icon('shopping-cart-fill'), arrow: icon('arrow-left-bold'), check: icon('check-bold') };

// ---------------------------------------------------------------------------------------------------------------
// Runs inside the page: builds one section's DOM, measuring text the way AppKit does.
function draw({ sec, F, ICONS }) {
  // A new root element each frame, so nothing of the last frame stays. (Chrome also runs with --disable-partial-raster:
  // with partial raster on, a stroked text's faint edge pixels came back two frames later.)
  const old = document.getElementById('root');
  const root = old.cloneNode(false);
  old.replaceWith(root);
  root.style.width = sec.W + 'px';
  root.style.height = sec.H + 'px';
  root.style.background = sec.bg || 'transparent';
  const px = (v) => `${v}px`;
  const put = (el, css) => { Object.assign(el.style, { position: 'absolute' }, css); root.appendChild(el); return el; };
  const div = () => document.createElement('div');
  const natural = (size) => (F.ascent + F.descent + F.gap) * size;   // AppKit line height, font leading included
  const shadow = (on, blur, dy, a) => on ? `drop-shadow(0 ${dy}px ${blur / 2}px rgba(0,0,0,${a}))` : 'none';

  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  // Symbols the Arabic font lacks are drawn as icons, so every system shows the same shape; emoji keep the
  // system's colour emoji, with no stroke.
  const SYM = { '←': ['arrow', ''], '→': ['arrow', 'scale(-1,1)'], '✓': ['check', ''], '✔': ['check', ''] };
  // Their size and place on the line follow the Mac's own glyphs: a long thin arrow across the middle of the letters,
  // a check standing on the baseline.
  function rich(text, strokePx) {
    let out = '';
    for (const part of text.split(/(\p{Extended_Pictographic}(?:️|‍\p{Extended_Pictographic}|\p{Emoji_Modifier})*|[←→✓✔])/u)) {
      if (!part) continue;
      if (SYM[part]) {
        const [n, t] = SYM[part];
        const st = strokePx ? `stroke="currentColor" stroke-width="${strokePx}" vector-effect="non-scaling-stroke" stroke-linejoin="round"` : '';
        out += `<svg class="sym ${n}" viewBox="${n === 'arrow' ? '28 44 200 168' : '24 56 216 160'}" preserveAspectRatio="none" ` +
               `style="transform:${t || 'none'}"><path d="${ICONS[n]}" fill="currentColor" ${st}/></svg>`;
      } else if (/\p{Extended_Pictographic}/u.test(part)) {
        out += `<span class="emo">${esc(part)}</span>`;
      } else {
        out += esc(part);
      }
    }
    return out;
  }

  // One run of text laid out like NSAttributedString.boundingRect(with: [w, ∞], [.usesLineFragmentOrigin, .usesFontLeading]).
  function textBlock(t, o) {
    const el = div();
    const L = natural(o.size) * (o.lh || 1);
    const lift = (L - natural(o.size)) / 2;   // AppKit puts a line's extra height above the letters; CSS splits it
    el.dir = /[؀-ۿ]/.test(t) ? 'rtl' : 'ltr';
    Object.assign(el.style, {
      left: px(o.x), top: px(o.top + lift), width: px(o.w), fontSize: px(o.size), lineHeight: px(L), color: o.color,
      textAlign: o.align === 'center' ? 'center' : o.align === 'left' ? 'left' : 'right', whiteSpace: 'pre-wrap',
      webkitTextStroke: o.stroke ? `${o.stroke}px ${o.strokeColor || o.color}` : '0', filter: o.filter || 'none',
    });
    el.innerHTML = rich(t, o.stroke || 0);
    if (o.under) el.className = 'under';   // the outline layer under the text
    return el;
  }
  function measure(el, L) {   // the widest line and the number of lines, as AppKit's boundingRect gives them
    const top = el.getBoundingClientRect().top;
    const n = Math.max(1, Math.round(el.getBoundingClientRect().height / L));
    const r = document.createRange();
    r.selectNodeContents(el);
    const lines = Array.from({ length: n }, () => [Infinity, -Infinity]);
    for (const b of r.getClientRects()) {
      if (b.width === 0) continue;
      const i = Math.min(n - 1, Math.max(0, Math.floor((b.top + b.height / 2 - top) / L)));
      lines[i] = [Math.min(lines[i][0], b.left), Math.max(lines[i][1], b.right)];
    }
    return { w: Math.ceil(Math.max(...lines.map(([a, b]) => b - a).filter((v) => v > 0), 0)), n };
  }

  function layerText(e) {
    const size = e.size ?? 40, w = e.w ?? 900, x = e.x ?? 0, color = e.color ?? '#1B2A22', align = e.align ?? 'right';
    const L = natural(size) * (e.lh ?? 1);
    const bold = e.bold ? size * 0.05 : 0;
    const probe = put(textBlock(e.t ?? '', { x, top: 0, w, size, lh: e.lh, color, align }), { visibility: 'hidden' });
    const m = measure(probe, L);
    probe.remove();
    const bh = Math.ceil(m.n * L);
    let top = e.y ?? 0;
    if ((e.valign ?? 'top') === 'center' && e.h) top += (e.h - bh) / 2;
    const o = { x, top, w, size, lh: e.lh, color, align };
    if (e.box) {
      const pad = e.pad ?? 20, r = e.radius ?? 16;
      const bx = align === 'center' ? x + w / 2 - m.w / 2 : align === 'left' ? x : x + w - m.w;
      const box = put(div(), { left: px(bx - pad), top: px(top - pad * 0.55), width: px(m.w + 2 * pad),
                               height: px(bh + pad * 1.1), borderRadius: px(r), background: e.box });
      if (e.shadow) box.style.boxShadow = '0 6px 18px rgba(0,0,0,0.18)';
      put(textBlock(e.t, { ...o, stroke: bold }), {});
    } else if (e.outline) {
      put(textBlock(e.t, { ...o, color: e.outline, stroke: size * (e.ow ?? 16) / 100, filter: shadow(e.shadow, 16, 6, 0.3),
                           under: true }), {});
      put(textBlock(e.t, { ...o, stroke: bold }), {});
    } else {
      put(textBlock(e.t, { ...o, stroke: bold, filter: shadow(e.shadow, 12, 3, 0.35) }), {});
    }
  }

  function layerRect(e) {
    const r = put(div(), { left: px(e.x ?? 0), top: px(e.y ?? 0), width: px(e.w ?? sec.W), height: px(e.h ?? sec.H),
                           borderRadius: px(e.radius ?? 0) });
    if (e.grad && e.grad.length === 2) r.style.background = `linear-gradient(to bottom, ${e.grad[0]}, ${e.grad[1]})`;
    else if (e.color) r.style.background = e.color;
    if (e.shadow) r.style.boxShadow = '0 10px 26px rgba(0,0,0,0.22)';
    if (e.stroke) {   // AppKit strokes on the path: half inside, half outside
      const sw = e.sw ?? 2;
      put(div(), { left: px((e.x ?? 0) - sw / 2), top: px((e.y ?? 0) - sw / 2), width: px((e.w ?? sec.W) + sw),
                   height: px((e.h ?? sec.H) + sw), boxSizing: 'border-box', border: `${sw}px solid ${e.stroke}`,
                   borderRadius: px((e.radius ?? 0) + sw / 2) });
    }
  }

  function layerImg(e, img) {
    const x = e.x ?? 0, y = e.y ?? 0, w = e.w ?? 100, h = e.circle ? w : (e.h ?? 100);
    const rad = e.circle ? '50%' : px(e.radius ?? 0);
    const contain = (e.mode ?? 'cover') === 'contain';
    if (e.ring) {
      const rw = e.rw ?? 10;
      const ring = put(div(), { left: px(x - rw), top: px(y - rw), width: px(w + 2 * rw), height: px(h + 2 * rw),
                                borderRadius: e.circle ? '50%' : px((e.radius ?? 0) + rw), background: e.ring });
      if (e.shadow) ring.style.filter = shadow(true, 26, 10, 0.22);
    } else if (e.shadow && !contain) {
      put(div(), { left: px(x), top: px(y), width: px(w), height: px(h), borderRadius: rad, background: '#FFFFFF',
                   filter: shadow(true, 26, 10, 0.22) });
    }
    const el = document.createElement('img');
    el.src = img.src;
    const op = String(e.alpha ?? 1);
    if (contain) {   // aspect fit, bottom-aligned: products stand on things
      const s = Math.min(w / img.w, h / img.h), dw = img.w * s, dh = img.h * s;
      put(el, { left: px(x + w / 2 - dw / 2), top: px(y + h - dh), width: px(dw), height: px(dh), opacity: op,
                filter: shadow(e.shadow, 30, 14, 0.28) });
    } else {
      put(el, { left: px(x), top: px(y), width: px(w), height: px(h), objectFit: 'cover', borderRadius: rad, opacity: op });
    }
  }

  function layerIcon(e) {
    const size = e.size ?? 60, pad = e.pad ?? 0, x = e.x ?? 0, y = e.y ?? 0, d = size + 2 * pad;
    if (e.bg) put(div(), { left: px(x), top: px(y), width: px(d), height: px(d), borderRadius: '50%', background: e.bg });
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.innerHTML = `<path d="${ICONS[e.icon]}" fill="${e.color ?? '#1E7A46'}"/>`;
    put(svg, { left: '0px', top: '0px', width: '256px', height: '256px', overflow: 'visible' });
    const bb = svg.getBBox();   // fit the shape itself to the box, as an SF Symbol's image is fitted
    const s = Math.min(size / bb.width, size / bb.height) * 0.82;   // an SF Symbol's image has a margin round the shape
    svg.setAttribute('viewBox', `${bb.x} ${bb.y} ${bb.width} ${bb.height}`);
    Object.assign(svg.style, { left: px(x + d / 2 - bb.width * s / 2), top: px(y + d / 2 - bb.height * s / 2),
                               width: px(bb.width * s), height: px(bb.height * s) });
  }

  function caption(sec) {
    const size = sec.size, padX = size * 0.45, padY = size * 0.22, L = natural(size);
    const words = sec.words.map((w, i) => `<span style="color:${i < sec.spoken ? sec.spokenColor : sec.restColor};` +
      `-webkit-text-stroke:${size * 0.05}px ${i < sec.spoken ? sec.spokenColor : sec.restColor}">${(i ? ' ' : '') + rich(w, size * 0.05)}</span>`);
    const line = put(div(), { left: '0px', top: '0px', fontSize: px(size), lineHeight: px(L), whiteSpace: 'pre' });
    line.dir = 'rtl';
    line.innerHTML = words.join('');
    const lw = line.getBoundingClientRect().width;
    const bw = lw + 2 * padX, bh = L + 2 * padY;
    const bx = (sec.W - lw) / 2 - padX, by = sec.H * sec.centerY - L / 2 - padY;
    const box = put(div(), { left: px(bx), top: px(by), width: px(bw), height: px(bh), borderRadius: '8px', background: sec.boxColor });
    root.insertBefore(box, line);
    Object.assign(line.style, { left: px(bx + padX), top: px(by + padY), width: px(lw) });
  }

  function cta(sec, img) {
    const W = sec.W, H = sec.H;
    const top = (yUp, h) => H - yUp - h;   // AppKit measures y from the bottom
    const pillY = top(H * 0.22, 130);
    put(div(), { left: '170px', top: px(pillY), width: '740px', height: '130px', borderRadius: '65px',
                              background: 'rgba(0,0,0,0.78)' });
    put(div(), { left: '169px', top: px(pillY - 1), width: '742px', height: '132px', boxSizing: 'border-box',
                 border: '2px solid rgba(255,255,255,0.35)', borderRadius: '66px' });
    const irX = 910 - 115, irY = top(H * 0.22 + 15, 100);
    const circle = put(div(), { left: px(irX), top: px(irY), width: '100px', height: '100px', borderRadius: '50%',
                                background: '#FFFFFF', overflow: 'hidden' });
    if (img) {   // the icon, fitted inside the circle (6 px in)
      const s = Math.min(88 / img.w, 88 / img.h), dw = img.w * s, dh = img.h * s;
      const el = document.createElement('img');
      el.src = img.src;
      Object.assign(el.style, { position: 'absolute', left: px(6 + (88 - dw) / 2), top: px(6 + (88 - dh) / 2),
                                width: px(dw), height: px(dh) });
      circle.appendChild(el);
    }
    const label = (t, size, color) => {
      const el = put(div(), { left: '0px', top: '0px', fontSize: px(size), lineHeight: px(natural(size)), color,
                              whiteSpace: 'pre', webkitTextStroke: `${size * 0.05}px ${color}` });
      el.dir = /[؀-ۿ]/.test(t) ? 'rtl' : 'ltr';
      el.innerHTML = rich(t, size * 0.05);
      const r = el.getBoundingClientRect();
      return { el, w: r.width, h: natural(size) };
    };
    const n = label(sec.name, 46, '#FFFFFF');
    Object.assign(n.el.style, { left: px(irX - 20 - n.w), top: px(pillY + 65 - n.h / 2) });
    const brX = 192, brY = top(H * 0.22 + 25, 80);
    const blue = 'rgb(26,120,242)';   // (0.10, 0.47, 0.95)
    put(div(), { left: px(brX), top: px(brY), width: '250px', height: '80px', borderRadius: '40px',
                 background: sec.state ? blue : '#FFFFFF' });
    const b = label(sec.state ? sec.pressed : sec.button, 40, sec.state ? '#FFFFFF' : '#000000');
    Object.assign(b.el.style, { left: px(brX + 125 - b.w / 2), top: px(brY + 40 - b.h / 2) });
    if (sec.state) {
      put(div(), { left: px(brX + 125 + 30), top: px(top(H * 0.22 + 25 - 40, 70)), width: '70px', height: '70px',
                   borderRadius: '50%', background: 'rgba(26,120,242,0.85)' });
    }
  }

  if (sec.kind === 'caption') return caption(sec);
  if (sec.kind === 'cta') return cta(sec, sec.img);
  for (const e of sec.els) {
    if (e.k === 'text') layerText(e);
    else if (e.k === 'rect') layerRect(e);
    else if (e.k === 'img') layerImg(e, e.img);
    else if (e.k === 'icon') layerIcon(e);
  }
}

// ---------------------------------------------------------------------------------------------------------------
const KINDS = new Set(['text', 'rect', 'img', 'icon']);
const ICON_NAMES = { 'cart.fill': 'cart', 'cart': 'cart', 'checkmark': 'check' };

async function imageInfo(page, p) {
  const src = dataUrl(p);
  const [w, h] = await page.evaluate(async (s) => {
    const i = new Image();
    i.src = s;
    await i.decode();
    return [i.naturalWidth, i.naturalHeight];
  }, src);
  return { src, w, h };
}

(async () => {
  const font = `data:font/otf;base64,${fs.readFileSync(job.font.path).toString('base64')}`;
  const emojiFace = job.emoji
    ? `@font-face { font-family: PackEmoji; src: url('data:font/ttf;base64,${fs.readFileSync(job.emoji).toString('base64')}'); }`
    : '';
  const F = job.font;
  const launch = { headless: true, args: ['--force-color-profile=srgb', '--font-render-hinting=none', '--disable-lcd-text', '--disable-partial-raster'] };
  if (job.chrome) launch.executablePath = job.chrome; else launch.channel = 'chrome';
  const browser = await chromium.launch(launch);
  const html = `<!doctype html><html><head><style>
      @font-face { font-family: PackFont; src: url('${font}');
        ascent-override: ${F.ascent * 100}%; descent-override: ${F.descent * 100}%; line-gap-override: ${F.gap * 100}%; }
      ${emojiFace}
      html, body { margin: 0; background: transparent; }
      #root { position: relative; overflow: hidden; font-family: PackFont; font-kerning: normal; }
      #root div { box-sizing: content-box; }
      .sym { display: inline-block; overflow: visible; margin: 0 0.06em; }
      .sym.arrow { width: 0.86em; height: 0.36em; vertical-align: 0.17em; }
      .sym.check { width: 0.62em; height: 0.56em; vertical-align: -0.04em; }
      .emo { -webkit-text-stroke: 0 !important; font-family: ${job.emoji ? 'PackEmoji, ' : ''}'Apple Color Emoji', 'Segoe UI Emoji', 'Noto Color Emoji', sans-serif; }
      .under .emo { visibility: hidden; }   /* Windows' vector emoji took the outline's colour and ringed the emoji */
      </style></head><body><div id="root"></div></body></html>`;
  // A fresh page for each frame size: after Chrome shrinks a page, a raster tile of the old size can come back.
  let page = null, size = '';
  async function pageFor(W, H) {
    if (page && size === `${W}x${H}`) return page;
    if (page) await page.close();
    page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
    size = `${W}x${H}`;
    await page.setContent(html);
    await page.evaluate(() => document.fonts.load('40px PackFont'));
    // The emoji font too, before any text is measured: loaded lazily, it would arrive after the box was sized.
    if (job.emoji) await page.evaluate(() => document.fonts.load('40px PackEmoji', '\u{1F525}'));
    if (!(await page.evaluate(() => document.fonts.check('40px PackFont')))) {
      throw new Error(`Chrome could not load the font ${job.font.path}`);
    }
    return page;
  }
  try {
    for (const sec of job.sections) {
      sec.W = Math.round(sec.W ?? 1080);
      sec.H = Math.round(sec.H ?? 1920);
      const page = await pageFor(sec.W, sec.H);
      if (sec.kind === 'layers') {
        for (const e of sec.els) {
          if (!KINDS.has(e.k)) throw new Error(`${path.basename(sec.out)}: element "${e.k}" isn't drawn by render.js (text, rect, img, icon)`);
          if (e.k === 'img') e.img = await imageInfo(page, e.path);
          if (e.k === 'icon') {
            e.icon = ICON_NAMES[e.name ?? 'checkmark'];
            if (!e.icon) throw new Error(`icon "${e.name}" has no drawing (cart.fill, checkmark)`);
          }
        }
      }
      if (sec.kind === 'cta' && sec.icon) sec.img = await imageInfo(page, sec.icon);
      await page.evaluate(draw, { sec, F, ICONS });
      await page.evaluate(() => Promise.all([...document.images].map((i) => i.decode())));
      const jpeg = /\.jpe?g$/i.test(sec.out);
      fs.mkdirSync(path.dirname(sec.out), { recursive: true });
      await page.screenshot({ path: sec.out, type: jpeg ? 'jpeg' : 'png', quality: jpeg ? 90 : undefined,
                              omitBackground: !jpeg, clip: { x: 0, y: 0, width: sec.W, height: sec.H } });
    }
    console.log(`rendered ${job.sections.length}`);
  } finally {
    await browser.close();
  }
})().catch((e) => { console.error('render.js: ' + String(e && e.message || e).split('\n')[0]); process.exit(1); });
