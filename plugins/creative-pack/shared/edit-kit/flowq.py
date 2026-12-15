"""flowq.py: watches the Flow queue for the student, so no clip is lost and no credit is spent twice.

It talks to flow-mcp's local API (http://127.0.0.1:8787, with the token flow-mcp keeps in ~/.flow-mcp/token): it reads
the queue, cancels, retries, lists and downloads. It never queues a new clip: queueing stays with flow_generate, after
the student's go-ahead.

  python3 flowq.py check
      Is flow-mcp up, signed in to Flow, in a project? Is a job stuck? (doctor.py runs this.)
  python3 flowq.py watch <flow-*.json> [--retries 2] [--trash-ok]
      Run it in the background right after flow_generate. It copies each finished clip to its file (the flow json's
      "outputs"), retries a failed clip or upload up to --retries times, and prints one line for everything that
      happens. On a time-out it stops the rest of the batch at once, looks in Flow for the clip (Flow often finishes
      it although flow-mcp missed it), saves it without new credits, then queues the rest again.
  python3 flowq.py recover <flow-*.json> [--trash-ok]
      The recovery alone, e.g. after a reconnect: saves clips Flow made that flow-mcp missed.

Why the time-out happens: flow-mcp knows a finished video by its title, renames it "<project>-scene-NN", and Flow
gives every clip of one kind the same title of its own ("Man recording podcast video"). A clip that times out stays
under Flow's title; the next clip gets the same title and flow-mcp can't tell it apart, so it times out too while it
renders and costs credits. Stopping the batch at the first time-out keeps it to one clip, which this script recovers.
--trash-ok (only when the student agreed) then moves Flow's copy to Flow's Trash (restorable), so the title is free.

Exit codes: 0 every clip saved · 1 some clips missing (see the summary) · 2 flow-mcp unreachable or nothing queued ·
3 flow-mcp stuck · 4 Google's bot check (stop for today).
"""
import argparse, difflib, json, os, re, shutil, sys, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
kit.setup()   # UTF-8 output and the pack's tool folders, on Mac and Windows
API = os.environ.get("FLOW_MCP_URL", "http://127.0.0.1:8787")
TOKEN_FILE = os.path.expanduser(os.environ.get("FLOW_MCP_TOKEN_FILE", "~/.flow-mcp/token"))
SEEN_FILE = os.path.expanduser("~/.cache/creative-pack/flowq-seen.json")   # when each running job was first seen
STUCK_MIN = 16          # flow-mcp gives up on a clip after 12 min; a job "running" past 16 min means it is stuck
POLL_S = 5
RENAMED = re.compile(r"-scene-\d+(-v\d+)?$")   # what flow-mcp names a clip it saw finish

RECONNECT = ("In Claude Code type /mcp, choose the flow server and Reconnect (or quit and reopen Claude Code). Then "
             "run flowq.py recover on the same flow json: Flow often finished the clip, and it is saved without new "
             "credits.")


class FlowDown(Exception):
    pass


def api(method, args=None, timeout=60):
    try:
        token = open(TOKEN_FILE, encoding="utf-8").read().strip()
    except OSError:
        raise FlowDown("flow-mcp has never run on this Mac (no ~/.flow-mcp/token). Run /creative-pack:creative-setup.")
    req = urllib.request.Request(f"{API}/api/{method}", data=json.dumps(args or {}).encode(), method="POST",
                                 headers={"x-flow-token": token, "content-type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=timeout))
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            body = json.loads(body).get("error", body)
        except ValueError:
            pass
        if e.code == 401:
            raise FlowDown("flow-mcp restarted since its token was read: run this again.")
        raise RuntimeError(f"flow-mcp {method}: {body}")
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        raise FlowDown(f"flow-mcp doesn't answer ({getattr(e, 'reason', e)}). {RECONNECT}")


def say(msg):
    print(msg, flush=True)


# --- matching a queue job to its scene ------------------------------------------------------------------------------
def load_flow(path):
    d = json.load(open(path, encoding="utf-8"))
    n = len(d["scenes"])
    outs = d.get("outputs")
    if not outs or len(outs) != n:
        raise SystemExit(f"{path} has no \"outputs\" for its {n} scenes: run the skill's planner again: plan.py, or plan_broll.py for cloning (it writes them)")
    return d


def scene_of(job, flow):
    """Index of the scene this job makes, by its prompt (flow-mcp wraps the prompt but keeps it whole)."""
    jp = job.get("prompt") or ""
    for i, sc in enumerate(flow["scenes"]):
        core = sc["prompt"].strip().rstrip(".")
        if core and core in jp:
            return i
    return None


def project_jobs(flow, status):
    """{scene index: newest job} for this flow json's project."""
    proj = flow["project"]
    out = {}
    for j in status.get("jobs", []):
        if os.path.basename((j.get("project") or "").rstrip("/\\")) != proj:
            continue
        i = scene_of(j, flow)
        if i is not None:
            out[i] = j          # the queue lists jobs oldest first, so the newest wins
    return out


def kind_of(err):
    e = (err or "").lower()
    if "unusual activity" in e:
        return "botcheck"
    if "policy" in e or "refused" in e:
        return "policy"
    if "timed out" in e:
        return "timeout"
    if "quote" in e and "credit" in e:
        return "price"
    return "failed"


def short(err, n=90):
    e = re.sub(r"\s+", " ", err or "").strip()
    return e if len(e) <= n else e[:n - 1] + "…"


# --- whisper check of a recovered talking clip ----------------------------------------------------------------------
def _norm(t):
    t = re.sub(r"[ً-ْٰـ]", "", t)
    t = re.sub("[أإآٱ]", "ا", t).replace("ى", "ي").replace("ة", "ه")
    return re.sub(r"[^\w\s]", " ", t).split()


def says(path, line):
    import words
    heard = " ".join(w for w, _, _ in words.whisper_words(path))
    a, b = words.number_tokens(_norm(line)), words.number_tokens(_norm(heard))
    return difflib.SequenceMatcher(None, "".join(a), "".join(b)).ratio(), heard


# --- seen-running bookkeeping, for "stuck" ----------------------------------------------------------------------------
def seen_running(jobs):
    """Minutes each running job has been seen running (across runs of this script)."""
    try:
        seen = json.load(open(SEEN_FILE, encoding="utf-8"))
    except (OSError, ValueError):
        seen = {}
    now = time.time()
    running = {j["id"] for j in jobs if j.get("status") == "running"}
    seen = {k: v for k, v in seen.items() if k in running}
    for k in running:
        seen.setdefault(k, now)
    os.makedirs(os.path.dirname(SEEN_FILE), exist_ok=True)
    json.dump(seen, open(SEEN_FILE, "w", encoding="utf-8"))
    return {k: (now - v) / 60 for k, v in seen.items()}


# --- recover --------------------------------------------------------------------------------------------------------
def wait_idle(limit_s=900):
    t0 = time.time()
    while time.time() - t0 < limit_s:
        st = api("status", {"detailed": False})
        if not any(j.get("status") == "running" for j in st.get("jobs", [])):
            return st
        time.sleep(POLL_S)
    raise FlowDown(f"a job is still running after {limit_s // 60} min. {RECONNECT}")


def recover(flow, missing, trash_ok):
    """Find clips Flow finished but flow-mcp missed, save them to their outputs. Returns the scene indexes saved."""
    wait_idle()
    titles = [a["name"] for a in api("assets", {"kind": "video"}, timeout=300) if not RENAMED.search(a["name"])]
    if not titles:
        say("  Flow has no unclaimed clip: the clip was not made")
        return []
    lines = flow.get("lines")
    if not lines:              # silent clips: Flow lists the newest first, and the batch stopped at this time-out
        if len(missing) != 1:
            say(f"  {len(missing)} silent clips are missing and Flow's copies can't be told apart: queue them again")
            return []
        titles = titles[:1]
    saved = []
    for title in titles:
        if not missing:
            break
        got = api("download", {"project": f"{flow['project']}-recovered", "assets": [title]}, timeout=600)
        files = [f for f in got.get("files", []) if f.endswith(".mp4")]
        if not files:
            continue
        f = files[0]
        if lines:                       # a talking clip: whisper tells which line it is
            best = max(((says(f, lines[i])[0], i) for i in missing), default=(0, None))
            if best[0] < 0.8:
                say(f"  «{title}»: says none of the missing lines (best {best[0]:.2f}), left in Flow")
                continue
            i = best[1]
        else:
            i = missing[0]
        out = flow["outputs"][i]
        os.makedirs(os.path.dirname(out), exist_ok=True)
        shutil.copyfile(f, out)
        missing.remove(i)
        saved.append(i)
        say(f"✅ clip {i + 1} recovered from Flow, no new credits → {out}")
        if trash_ok:
            try:
                api("trash", {"name": title}, timeout=300)
                say(f"  Flow's copy «{title}» moved to Flow's Trash (restorable), so the next clip gets a title of its own")
            except RuntimeError as e:
                say(f"  ⚠️ could not move «{title}» to Flow's Trash ({short(str(e), 120)}). Ask the student to rename "
                    "or trash it in Flow: until then a later clip can time out the same way")
        else:
            say(f"  ⚠️ Flow still holds it as «{title}». With the student's OK, run again with --trash-ok to move it to "
                "Flow's Trash (restorable); until then a later clip can time out the same way")
    return saved


# --- check ----------------------------------------------------------------------------------------------------------
def cmd_check(_):
    try:
        st = api("status", {"detailed": False}, timeout=20)
    except FlowDown as e:
        say(f"❌ {e}")
        return 2
    fl = st.get("flow", {})
    if not fl.get("signedIn"):
        say("❌ Flow is signed out: in the flow-mcp folder run `npm run login` and sign in in Flow's own Chrome window")
        return 2
    jobs = st.get("jobs", [])
    mins = seen_running(jobs)
    for j in jobs:
        if j.get("status") == "running":
            m = mins.get(j["id"], 0)
            where = os.path.basename((j.get("project") or "").rstrip("/\\"))
            if m >= STUCK_MIN:
                say(f"❌ flow-mcp is stuck: {where} {j.get('scene')} has been running for {m:.0f} min. {RECONNECT}")
                return 3
            say(f"✅ flow-mcp up · generating {where} {j.get('scene')} {j.get('progress') or ''}".rstrip()
                + (f" (seen running {m:.0f} min)" if m >= 1 else ""))
            return 0
    q = sum(j.get("status") == "queued" for j in jobs)
    say("✅ flow-mcp up, signed in" + (", a Flow project open" if fl.get("inProject") else ", no project open yet")
        + (f" · {q} clip(s) queued" if q else " · queue idle"))
    return 0


# --- watch ----------------------------------------------------------------------------------------------------------
def cmd_watch(a):
    flow = load_flow(a.flow)
    n = len(flow["scenes"])
    tries = {}                  # scene -> retries done by this watch
    done_jobs, handled = set(), set()
    active = set()              # jobs seen queued or running by this watch: only these are retried
    t0 = time.time()
    say(f"watching {flow['project']}: {n} clip(s)")
    while True:
        try:
            st = api("status", {"detailed": False})
        except FlowDown as e:
            say(f"❌ {e}")
            return 2
        # "pacing" is flow-mcp's own pause between two clips ("pacing: next generation in 35s"), the human-like rhythm
        # it keeps on purpose: nothing to act on. Treating it as a stop ended a real 8-clip run (2026-12-13). Google's
        # bot check comes as a job error ("unusual activity"), handled below.
        mine = project_jobs(flow, st)
        if not mine:
            if time.time() - t0 > 90:
                say("nothing queued for this project: queue the flow json with flow_generate first")
                return 2
            time.sleep(POLL_S)
            continue
        mins = seen_running(st.get("jobs", []))
        active |= {j["id"] for j in mine.values() if j["status"] in ("queued", "running")}
        acted = False
        for i, j in sorted(mine.items()):
            key = (j["id"], j.get("status"), j.get("attempts"))
            if j["status"] == "done" and j["id"] not in done_jobs:
                done_jobs.add(j["id"])
                src = next((f for f in j.get("files", []) if f.endswith(".mp4")), None)
                if src:
                    out = flow["outputs"][i]
                    os.makedirs(os.path.dirname(out), exist_ok=True)
                    shutil.copyfile(src, out)
                    say(f"✅ clip {i + 1} saved → {out}")
            elif j["status"] == "running" and mins.get(j["id"], 0) >= STUCK_MIN:
                say(f"❌ flow-mcp is stuck on clip {i + 1} ({mins[j['id']]:.0f} min). {RECONNECT}")
                return 3
            elif j["status"] == "failed" and j["id"] in active and key not in handled:
                handled.add(key)
                acted = True
                k = kind_of(j.get("error"))
                if k == "botcheck":
                    for jj in mine.values():
                        if jj["status"] == "queued":
                            api("cancel", {"job_id": jj["id"]})
                    say("⛔ Google's bot check (\"unusual activity\"). The rest of the batch is cancelled. Stop for "
                        "today and tell the student; resume later in smaller batches. Never work around it.")
                    return 4
                if k == "policy":
                    say(f"⛔ clip {i + 1}: Flow refused the wording (nothing spent). Run plan.py with --reword "
                        f"{i + 1}, show the student the safer wording, and queue it only after their OK")
                    continue
                if k == "price":
                    say(f"⛔ clip {i + 1}: {short(j.get('error'))} (nothing spent). Not retried")
                    continue
                if k == "timeout":
                    stopped = [jj["id"] for jj in mine.values() if jj["status"] == "queued"]
                    for jid in stopped:
                        api("cancel", {"job_id": jid})
                    say(f"⏳ clip {i + 1} timed out, but Flow may have made it. "
                        + (f"Stopped the {len(stopped)} clip(s) behind it; " if stopped else "")
                        + "looking for it in Flow…")
                    try:
                        got = recover(flow, [i], a.trash_ok)
                    except (FlowDown, RuntimeError) as e:
                        say(f"❌ recovery failed: {short(str(e), 160)}")
                        return 3
                    if got:
                        done_jobs.add(j["id"])
                    elif tries.get(i, 0) < a.retries:
                        tries[i] = tries.get(i, 0) + 1
                        stopped.insert(0, j["id"])
                        say(f"↻ clip {i + 1} was not made: queued again ({tries[i]}/{a.retries})")
                    if stopped:
                        api("retry", {"job_ids": stopped})
                        handled = {h for h in handled if h[0] not in stopped}
                        say(f"↻ {len(stopped)} clip(s) queued again")
                    continue
                if tries.get(i, 0) < a.retries:
                    tries[i] = tries.get(i, 0) + 1
                    api("retry", {"job_ids": [j["id"]]})
                    handled = {h for h in handled if h[0] != j["id"]}
                    say(f"↻ clip {i + 1} failed ({short(j.get('error'), 70)}): trying again ({tries[i]}/{a.retries})")
                else:
                    say(f"❌ clip {i + 1} failed {tries.get(i, 0) + 1} times ({short(j.get('error'), 90)}). Tell the student;"
                        " nothing more is queued for it")
        busy = any(j["status"] in ("queued", "running") for j in mine.values())
        if not busy and not acted:
            saved = [i for i in range(n) if os.path.isfile(flow["outputs"][i])]
            missing = [i + 1 for i in range(n) if i not in saved]
            queued = sorted(i + 1 for i, j in mine.items() if j["id"] in active)
            say(f"done: {len(saved)} of {n} clip(s) on disk" + (f"; missing: {', '.join(map(str, missing))}" if missing else "")
                + ("" if len(queued) == n else f" (this batch queued: {', '.join(map(str, queued))})"))
            return 0 if not [m for m in missing if m in queued] else 1
        time.sleep(POLL_S)


def cmd_recover(a):
    flow = load_flow(a.flow)
    missing = [i for i, o in enumerate(flow["outputs"]) if not os.path.isfile(o)]
    if not missing:
        say("every clip is already on disk")
        return 0
    say(f"missing: clip {', '.join(str(i + 1) for i in missing)}")
    try:
        recover(flow, missing, a.trash_ok)
    except (FlowDown, RuntimeError) as e:
        say(f"❌ {short(str(e), 200)}")
        return 2
    left = [i + 1 for i, o in enumerate(flow["outputs"]) if not os.path.isfile(o)]
    say("every clip is on disk" if not left else f"still missing: clip {', '.join(map(str, left))}: queue only these again")
    return 0 if not left else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    w = sub.add_parser("watch")
    w.add_argument("flow")
    w.add_argument("--retries", type=int, default=2)
    w.add_argument("--trash-ok", action="store_true")
    r = sub.add_parser("recover")
    r.add_argument("flow")
    r.add_argument("--trash-ok", action="store_true")
    a = ap.parse_args()
    sys.exit({"check": cmd_check, "watch": cmd_watch, "recover": cmd_recover}[a.cmd](a))


if __name__ == "__main__":
    main()
