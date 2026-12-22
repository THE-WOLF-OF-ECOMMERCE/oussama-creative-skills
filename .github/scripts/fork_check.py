#!/usr/bin/env python3
"""fork_check.py: no workflow may hand this repository's secrets (FISH_API_KEY) to code or events from outside.

In a public repository anyone can fork it, open a pull request, an issue or a comment, or star it. A workflow that
one of those events starts runs with this repository's secrets when its trigger is pull_request_target,
workflow_run, issue_comment, issues, discussion, fork, watch and the like. (A pull_request from a fork gets no
secrets: GitHub withholds them.) So:

  dangerous-trigger  a workflow triggered by pull_request_target or workflow_run (they run fork-started work with the
                     base repository's token and secrets)
  secret-trigger     a workflow that reads secrets.* and can be started by anything but push, workflow_dispatch or
                     schedule (only people with write access can cause those three)
  permissions        a workflow without a top-level permissions: block, or with write access in it

  python3 .github/scripts/fork_check.py      exit 0 clean, 1 with one line per finding

Each workflow's guard job runs it first. Stdlib only: it reads the top-level "on:" block by indentation.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SAFE_WITH_SECRETS = {"push", "workflow_dispatch", "schedule"}
DANGEROUS = {"pull_request_target", "workflow_run"}
SECRET = re.compile(r"\bsecrets\s*[.\[)]")
TOP = re.compile(r"""^(?:on|"on"|'on'|true)\s*:\s*(.*)$""")


def triggers(lines):
    """The event names under the top-level on: key."""
    for i, line in enumerate(lines):
        m = TOP.match(line)
        if not m:
            continue
        rest = m.group(1).split(" #")[0].strip()
        if rest:   # on: push   or   on: [push, workflow_dispatch]
            return {x.strip().strip("'\"") for x in rest.strip("[]").split(",") if x.strip()}
        found, indent = set(), None
        for sub in lines[i + 1:]:
            if not sub.strip() or sub.lstrip().startswith("#"):
                continue
            width = len(sub) - len(sub.lstrip())
            if width == 0:
                break
            if indent is None:
                indent = width
            if width == indent:
                found.add(sub.strip().lstrip("- ").split(":")[0].strip().strip("'\""))
        return found
    return set()


def permissions(lines):
    """The lines of the top-level permissions: block, or None when there is none."""
    for i, line in enumerate(lines):
        if re.match(r"^permissions\s*:", line):
            rest = line.split(":", 1)[1].split(" #")[0].strip()
            if rest:
                return [rest]
            block = []
            for sub in lines[i + 1:]:
                if sub.strip() and not sub[0].isspace():
                    break
                block.append(sub.strip())
            return block
    return None


def main():
    found = []
    flows = sorted((ROOT / ".github" / "workflows").glob("*.y*ml"))
    for f in flows:
        rel = f.relative_to(ROOT).as_posix()
        lines = f.read_text(encoding="utf-8").splitlines()
        code = "\n".join(x for x in lines if not x.lstrip().startswith("#"))
        on = triggers(lines)
        if not on:
            found.append(f"{rel}: triggers   could not read the top-level on: block")
        for t in sorted(on & DANGEROUS):
            found.append(f"{rel}: dangerous-trigger   {t}")
        if SECRET.search(code):
            for t in sorted(on - SAFE_WITH_SECRETS):
                found.append(f"{rel}: secret-trigger   reads secrets and runs on {t}")
        perms = permissions(lines)
        if perms is None:
            found.append(f"{rel}: permissions   no top-level permissions: block (the token's default applies)")
        elif any("write" in p for p in perms):
            found.append(f"{rel}: permissions   write access: {', '.join(p for p in perms if 'write' in p)}")
    for line in found:
        print(line)
    print(f"{len(flows)} workflow(s), {len(found)} finding(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
