// flow_why.js: what Flow itself says about its failed tiles, so a failure is never named by guesswork.
// Usage: node flow_why.js            (the open Flow project, in flow-mcp's own Chrome)
// Prints one line for each failed tile at the top of the project ("Failed …" and Flow's message), whether Flow shows
// its "Add AI credits" link, and the cause from Flow's words: the bot check, the plan, a policy refusal, or other.
// Reads only, never clicks: it attaches to Flow's Chrome the way cloning's flow_grab.js does. flow-mcp re-points its
// downloads before each one, so a second reader does not disturb it.
// flow-mcp's folder: FLOW_MCP_DIR, or ~/flow-mcp. Its Chrome port: FLOW_MCP_CDP_PORT, or 9333 (flow-mcp's default).
// Exit: 0 read (see the "cause" line) · 1 Flow's Chrome or a project tab not found.
const os = require('os');
const path = require('path');
const FLOW_MCP_DIR = process.env.FLOW_MCP_DIR || path.join(os.homedir(), 'flow-mcp');   // os.homedir(): Mac and Windows
const PORT = process.env.FLOW_MCP_CDP_PORT || '9333';
const { chromium } = require(path.join(FLOW_MCP_DIR, 'node_modules', 'playwright-core'));

// The same words flowq.py matches (kind_of), so the two never disagree.
const BOT = /unusual activity/i;
const POLICY = /polic|violat|prominent|safety|not allowed|guideline/i;
const PLAN = /add ai credits|not enough credits|out of credits|no credits|insufficient|quota|limit|upgrade|ran out|run out/i;

(async () => {
  const b = await chromium.connectOverCDP(`http://127.0.0.1:${PORT}`);
  let page;
  for (const c of b.contexts()) for (const p of c.pages()) if (p.url().includes('/project/')) page = p;
  if (!page) { console.log('no Flow project tab open in flow-mcp\'s Chrome'); process.exit(1); }
  const seen = await page.evaluate(() => {
    const clean = (s) => (s || '').replace(/\s+/g, ' ').trim();
    const tiles = [...document.querySelectorAll('flow-grid-tile-container')].slice(0, 40);
    const failed = tiles.filter((t) => t.querySelector('flow-error-tile')).map((t) => {
      const e = t.querySelector('flow-error-tile');
      const msg = e.querySelector('.error-message-text');
      return { title: clean(t.getAttribute('aria-label')).slice(0, 70), text: clean((msg || e).innerText).slice(0, 400) };
    });
    const credits = [...document.querySelectorAll('a, button')].some((a) => /add ai credits/i.test(a.innerText || ''));
    return { failed, credits, tiles: tiles.length };
  });
  console.log(`Flow project: ${page.url()}`);
  console.log(`${seen.tiles} tile(s) at the top, ${seen.failed.length} failed`);
  for (const f of seen.failed) console.log(`❌ ${f.title || '(no title)'}: ${f.text}`);
  if (seen.credits) console.log('Flow shows its "Add AI credits" link (a low balance)');
  const all = seen.failed.map((f) => f.text).join(' ');
  const cause = BOT.test(all) ? 'botcheck: Google\'s bot check, in Flow\'s own words'
    : PLAN.test(all) || seen.credits ? 'plan: Flow speaks of credits or a limit: out of generations or credits'
    : POLICY.test(all) ? 'policy: Flow refused the wording'
    : seen.failed.length ? 'other: none of the known causes; tell the student Flow\'s own words above'
    : 'none: no failed tile at the top of the project';
  console.log(`cause: ${cause}`);
  process.exit(0);
})().catch((e) => { console.error(e.message.split('\n')[0]); process.exit(1); });
