#!/usr/bin/env python3
"""minutes_guard.py: stop CI before it uses up the month's included Actions minutes, while the repository is private.

A public repository runs GitHub's standard hosted runners (ubuntu, windows, macos) for free: there the guard counts
the minutes for the run's page and always runs the job. The workflow passes PRIVATE from
github.event.repository.private; anything but "false" counts as private, so an unknown visibility keeps the limit.

While private: GitHub Free includes $12 of Actions a month: 1,200 Windows minutes ($0.010 each) or about 190 macOS
minutes ($0.062), from the same allowance. This script adds up this repository's job minutes since the 1st of the
month (UTC) from the Actions API, each job rounded up to a whole minute as GitHub bills it, and tells the guarded job
to run or not.

  python3 minutes_guard.py windows 600    run only while this month's Windows minutes are under 600
  python3 minutes_guard.py macos 60       run only while this month's macOS minutes are under 60

FORCE=true (a manual run with "force" ticked) runs past the limit; the minutes are still printed.
If the API can't be read, a private repository's guarded job is skipped: an unknown count never spends minutes.
It counts this repository only. The account's other private repositories share the allowance: check
Settings > Billing for the real total.
Writes run=true or run=false to $GITHUB_OUTPUT, and a one-line summary to the run's page.
"""
import datetime
import json
import math
import os
import sys
import urllib.request

PRICE = {"linux": 0.006, "windows": 0.010, "macos": 0.062}   # dollars a minute, GitHub-hosted standard runners
INCLUDED = 12.0                                              # dollars a month on GitHub Free ($18 on Pro)


def get(path):
    api = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    req = urllib.request.Request(api + path, headers={
        "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
        "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def when(s):
    return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)


def os_of(job):
    where = (" ".join(job.get("labels") or []) + " " + (job.get("runner_name") or "")).lower()
    return "windows" if "windows" in where else "macos" if "macos" in where else "linux"


def used_this_month(repo, now):
    used = dict(linux=0, windows=0, macos=0)
    start = now.strftime("%Y-%m-01")
    page = 1
    while True:
        runs = get(f"/repos/{repo}/actions/runs?created=%3E%3D{start}&per_page=100&page={page}")["workflow_runs"]
        for run in runs:
            jpage = 1
            while True:
                jobs = get(f"/repos/{repo}/actions/runs/{run['id']}/jobs?filter=all&per_page=100&page={jpage}")["jobs"]
                for job in jobs:
                    if not job.get("started_at") or job.get("conclusion") == "skipped":
                        continue
                    end = when(job["completed_at"]) if job.get("completed_at") else now
                    secs = (end - when(job["started_at"])).total_seconds()
                    if secs > 0:
                        used[os_of(job)] += math.ceil(secs / 60)
                if len(jobs) < 100:
                    break
                jpage += 1
        if len(runs) < 100:
            return used
        page += 1


def say(line, out):
    print(line)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(line + "\n\n")
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a", encoding="utf-8") as f:
        f.write(f"run={'true' if out else 'false'}\n")


def main():
    kind, limit = sys.argv[1], float(sys.argv[2])
    force = os.environ.get("FORCE", "").lower() == "true"
    public = os.environ.get("PRIVATE", "").lower() == "false"
    now = datetime.datetime.now(datetime.timezone.utc)
    try:
        used = used_this_month(os.environ["GITHUB_REPOSITORY"], now)
    except Exception as e:   # no count, no spending (unless public: then it costs nothing)
        print(f"::warning::minutes guard: could not read this month's Actions usage ({type(e).__name__}: {e})")
        if public:
            return say(f"Minutes guard: usage unknown; public repository, standard runners are free: {kind} job runs.",
                       True)
        return say(f"Minutes guard: usage unknown, {kind} job skipped" + (" (forced: runs anyway)" if force else ""),
                   force)
    if public:
        return say(f"Minutes guard, this repo since {now:%Y-%m-01} (UTC): Windows {used['windows']} min, macOS "
                   f"{used['macos']} min, Linux {used['linux']} min. Public repository: standard runners are free, "
                   f"no limit. Runs.", True)
    cost = sum(PRICE[k] * v for k, v in used.items())
    line = (f"Minutes guard, this repo since {now:%Y-%m-01} (UTC): Windows {used['windows']} min, macOS "
            f"{used['macos']} min, Linux {used['linux']} min ≈ ${cost:.2f} of the ${INCLUDED:.0f} a month GitHub "
            f"Free includes. Limit for {kind}: {limit:g} min.")
    if used[kind] < limit:
        return say(line + " Runs.", True)
    if force:
        return say(line + " Over the limit, forced: runs.", True)
    print(f"::warning::{kind} minutes this month ({used[kind]}) are at the limit ({limit:g}): job skipped. "
          "Run the workflow by hand with 'force' to run it anyway.")
    return say(line + " Over the limit: skipped.", False)


if __name__ == "__main__":
    main()
