#!/bin/bash
# doctor.sh: checks everything the creative pack needs on this Mac and prints a ✅ / ❌ table, with the fix for
# every ❌. It only looks: it installs nothing, changes nothing, and never prints a key (keys are checked for
# presence only).
#
#   bash "${CLAUDE_PLUGIN_ROOT}/skills/creative-setup/scripts/doctor.sh"
#   bash "${CLAUDE_PLUGIN_ROOT}/skills/creative-setup/scripts/doctor.sh" --for short-podcast
#   bash "${CLAUDE_PLUGIN_ROOT}/skills/creative-setup/scripts/doctor.sh" --for animation
#
# --for <skill> checks only what that skill needs: short-podcast uses the voice Flow makes inside each clip, so a
# missing Fish Audio SDK or key shows ➖ instead of ❌ there. animation needs everything (its narrator is Fish Audio).
#
# Exit 0 when nothing is ❌ (⚠️ and ➖ never block), 1 otherwise.
#
# On a Mac without the Command Line Tools, /usr/bin/python3, git and swiftc are placeholders that open Apple's
# "install developer tools" window when run. This script checks for the tools first and never runs those
# placeholders.

set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
KIT="$(cd "$HERE/../../../shared/edit-kit" 2>/dev/null && pwd)"
BIN="${CREATIVE_PACK_BIN:-$HOME/.cache/creative-pack/bin}"
FLOW_DIR="${FLOW_MCP_DIR:-$HOME/flow-mcp}"
FLOW_HOME="$HOME/.flow-mcp"
MODEL="${WHISPER_MODEL:-$FLOW_HOME/models/ggml-large-v3-turbo-q5_0.bin}"
MODEL_BYTES=574041195
MODEL_URL="https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q5_0.bin"

FOR=""
[ "${1:-}" = "--for" ] && FOR="${2:-}"
NEED_FISH=1
[ "$FOR" = "short-podcast" ] && NEED_FISH=0

n_ok=0; n_bad=0; n_warn=0

# row <ok|bad|warn|skip> <check> <what was found> [fix, may hold several lines]
row() {
  local icon
  case "$1" in
    ok)   icon="✅"; n_ok=$((n_ok + 1)) ;;
    bad)  icon="❌"; n_bad=$((n_bad + 1)) ;;
    warn) icon="⚠️"; n_warn=$((n_warn + 1)) ;;
    skip) icon="➖" ;;
  esac
  printf ' %s  %-20s %s\n' "$icon" "$2" "$3"
  if [ "$1" != ok ] && [ -n "${4:-}" ]; then
    local first=1
    while IFS= read -r line; do
      if [ $first = 1 ]; then printf '     %-20s fix: %s\n' "" "$line"; first=0
      else printf '     %-20s      %s\n' "" "$line"; fi
    done <<< "$4"
  fi
}

# Run a command for at most $1 seconds (macOS has no `timeout`). Its output goes to stdout as usual.
with_timeout() {
  local t=$1; shift
  "$@" & local pid=$!
  ( sleep "$t"; kill "$pid" ) >/dev/null 2>&1 & local killer=$!
  wait "$pid" 2>/dev/null; local rc=$?
  kill "$killer" >/dev/null 2>&1; wait "$killer" 2>/dev/null
  return $rc
}

have() { command -v "$1" >/dev/null 2>&1; }

# A Fish Audio row: a ❌ becomes ➖ for a skill that doesn't use Fish Audio (--for short-podcast).
fishrow() {
  if [ "$1" = bad ] && [ $NEED_FISH = 0 ]; then row skip "$2" "not needed for $FOR (its voices come from Flow)"
  else row "$@"; fi
}

# A path as the student can paste it into Terminal: the home folder written as $HOME (shorter, and works in quotes).
h() { case "$1" in "$HOME"/*) printf '$HOME%s' "${1#"$HOME"}" ;; *) printf '%s' "$1" ;; esac; }

echo
echo " Creative pack: setup check"
echo

# 1. macOS ----------------------------------------------------------------------------------------------------
if [ "$(uname -s)" != "Darwin" ]; then
  row bad "macOS" "this is $(uname -s)" "The pack runs on a Mac only for now (the text renderers use macOS). See ROADMAP.md."
  echo; echo " Result: not a Mac, nothing else checked."; exit 1
fi
row ok "macOS" "$(sw_vers -productVersion 2>/dev/null) ($(uname -m))"

# 2. Command Line Tools (swiftc, git, python3) ---------------------------------------------------------------
CLT=0; SWIFTC=""
DEVDIR="$(xcode-select -p 2>/dev/null || true)"
if [ -n "$DEVDIR" ]; then
  for c in "$DEVDIR/usr/bin/swiftc" "$DEVDIR/Toolchains/XcodeDefault.xctoolchain/usr/bin/swiftc"; do
    [ -x "$c" ] && { SWIFTC="$c"; break; }
  done
fi
if [ -n "$SWIFTC" ]; then
  if sv="$("$SWIFTC" --version 2>&1)"; then
    CLT=1
    gv="$(git --version 2>/dev/null | awk '{print $3}')"
    row ok "Command Line Tools" "Swift $(echo "$sv" | grep -oE 'Swift version [0-9.]+' | head -1 | awk '{print $3}'), git ${gv:-?}"
  else
    row bad "Command Line Tools" "swiftc is there but won't run: $(echo "$sv" | head -1 | cut -c1-70)" \
"If it mentions a licence: sudo xcodebuild -license accept   (run it yourself in Terminal: it asks for your Mac password)"
  fi
else
  row bad "Command Line Tools" "not installed (no swiftc, git or python3 yet)" \
"xcode-select --install
A window opens: click Install, accept, and wait until it says done (about 5-15 minutes)."
fi

# 3. Homebrew -------------------------------------------------------------------------------------------------
BREW_OFF=""
if have brew; then
  row ok "Homebrew" "$(brew --version 2>/dev/null | head -1 | awk '{print $2}')"
else
  for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do [ -x "$b" ] && BREW_OFF="$b"; done
  if [ -n "$BREW_OFF" ]; then
    if grep -qs "shellenv" "$HOME/.zprofile"; then
      row bad "Homebrew" "installed, but this window started before it" \
"Quit Claude Code (and VS Code) completely and open it again, so it picks up Homebrew."
    else
      row bad "Homebrew" "installed at $BREW_OFF but not on your PATH" \
"echo 'eval \"\$($BREW_OFF shellenv)\"' >> ~/.zprofile
Then quit Claude Code (and VS Code) completely and open it again."
    fi
  else
    row bad "Homebrew" "not installed" \
"Run this yourself in the Terminal app (it asks for your Mac password, which only you should type):
/bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"
At the end it prints 'Next steps' with two lines to copy: run them, then reopen Claude Code."
  fi
fi
BI="brew install"

# 4. ffmpeg / ffprobe and the filters the edits use -----------------------------------------------------------
if have ffmpeg && have ffprobe; then
  fv="$(ffmpeg -version 2>/dev/null | head -1 | awk '{print $3}')"
  filters="$(ffmpeg -hide_banner -filters 2>/dev/null)"
  missing=""
  for f in xfade loudnorm ebur128 alimiter delogo gblur zoompan; do
    echo "$filters" | grep -qE "^ [^ ]+ $f " || missing="$missing $f"
  done
  if [ -z "$missing" ]; then row ok "ffmpeg" "$fv"
  else row bad "ffmpeg" "$fv is missing filters:$missing" "brew install ffmpeg   (or brew upgrade ffmpeg)"; fi
else
  row bad "ffmpeg" "not installed" "$BI ffmpeg"
fi

# 5. whisper.cpp and its model ---------------------------------------------------------------------------------
if have whisper-cli; then row ok "whisper-cli" "$(command -v whisper-cli)"
else row bad "whisper-cli" "not installed" "$BI whisper-cpp"; fi

if [ -f "$MODEL" ]; then
  sz="$(stat -f %z "$MODEL" 2>/dev/null || echo 0)"
  if [ "$sz" -ge "$MODEL_BYTES" ] || { [ -n "${WHISPER_MODEL:-}" ] && [ "$sz" -gt 100000000 ]; }; then
    row ok "Whisper model" "$(basename "$MODEL") ($((sz / 1000000)) MB)"
  else
    row bad "Whisper model" "incomplete download ($((sz / 1000000)) of 574 MB)" \
"curl -L -C - -o \"$(h "$MODEL")\" $MODEL_URL"
  fi
else
  row bad "Whisper model" "not downloaded (574 MB)" \
"mkdir -p \"$(h "$(dirname "$MODEL")")\" && curl -L -o \"$(h "$MODEL")\" $MODEL_URL"
fi

# 6. Python 3 and the Fish Audio SDK ---------------------------------------------------------------------------
PY_OK=0
PY="$(command -v python3 || true)"
if [ -z "$PY" ]; then
  row bad "Python 3" "not found" "Install the Command Line Tools (above): they include python3."
elif [ "$PY" = "/usr/bin/python3" ] && [ $CLT = 0 ]; then
  row bad "Python 3" "comes with the Command Line Tools" "Install the Command Line Tools first (above)."
else
  pv="$(python3 -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])' 2>/dev/null || true)"
  if [ -n "$pv" ] && python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then
    PY_OK=1; row ok "Python 3" "$pv ($PY)"
  else
    row bad "Python 3" "${pv:-broken} at $PY (need 3.9 or newer)" "Install the Command Line Tools (xcode-select --install)."
  fi
fi
if [ $PY_OK = 1 ]; then
  if python3 -c 'import fishaudio' 2>/dev/null; then
    row ok "Fish Audio SDK" "fish-audio-sdk $(python3 -c 'import importlib.metadata as m; print(m.version("fish-audio-sdk"))' 2>/dev/null)"
  else
    managed="$(python3 -c 'import os, sysconfig; print(int(os.path.exists(os.path.join(sysconfig.get_path("stdlib"), "EXTERNALLY-MANAGED"))))' 2>/dev/null)"
    if [ "$managed" = 1 ]; then
      fishrow bad "Fish Audio SDK" "not installed" \
"python3 -m pip install --user --break-system-packages fish-audio-sdk
(Your python3 is Homebrew's, which refuses plain installs. --user keeps the SDK in your own folder; it doesn't touch Homebrew's packages.)"
    else
      fishrow bad "Fish Audio SDK" "not installed" "python3 -m pip install --user fish-audio-sdk"
    fi
  fi
else
  fishrow bad "Fish Audio SDK" "needs Python 3 first" "python3 -m pip install --user fish-audio-sdk   (after Python 3 works)"
fi

# 7. Node.js -----------------------------------------------------------------------------------------------------
if have node; then
  nv="$(node -v 2>/dev/null)"; major="$(echo "$nv" | sed -E 's/^v([0-9]+).*/\1/')"
  if [ "${major:-0}" -ge 22 ] 2>/dev/null; then row ok "Node.js" "$nv"
  else row bad "Node.js" "$nv (flow-mcp needs 22 or newer)" "brew upgrade node   (or brew install node)"; fi
else
  row bad "Node.js" "not installed" "$BI node"
fi

# 8. Google Chrome (flow-mcp drives its own Chrome window) ------------------------------------------------------
CHROME=""
for c in "${FLOW_MCP_CHROME:-}" "/Applications/Google Chrome.app" "$HOME/Applications/Google Chrome.app"; do
  [ -n "$c" ] && [ -e "$c" ] && { CHROME="$c"; break; }
done
if [ -n "$CHROME" ]; then row ok "Google Chrome" "$CHROME"
else row bad "Google Chrome" "not installed" \
"brew install --cask google-chrome
(or download it from https://www.google.com/chrome/ and drag it into Applications)"; fi

# 9. flow-mcp ------------------------------------------------------------------------------------------------------
FLOW_BUILD="cd \"$(h "$FLOW_DIR")\" && npm install && npm run build"
if [ ! -d "$FLOW_DIR" ]; then
  row bad "flow-mcp" "not downloaded" \
"cd ~ && git clone https://github.com/GTAI-1/flow-mcp.git && cd flow-mcp && npm install && npm run build"
elif [ ! -d "$FLOW_DIR/node_modules/playwright-core" ]; then
  row bad "flow-mcp" "downloaded but not installed" "$FLOW_BUILD"
elif [ ! -f "$FLOW_DIR/dist/index.js" ]; then
  row bad "flow-mcp" "installed but not built" "cd \"$(h "$FLOW_DIR")\" && npm run build"
else
  row ok "flow-mcp" "$(grep -m1 '"version"' "$FLOW_DIR/package.json" | grep -oE '[0-9]+\.[0-9]+\.[0-9]+') in $FLOW_DIR"
fi

# 9b. flow-mcp up to date. Flow changes its page often and flow-mcp follows it: a copy from before Flow's December
# update (2026-12-07) can't pick an image shape at all ("Flow has no "1:1" option"). Setup clones it once and nothing
# updates it, so compare with GitHub (read-only: ls-remote changes nothing here).
if [ $CLT = 1 ] && [ -d "$FLOW_DIR/.git" ]; then
  here="$(git -C "$FLOW_DIR" rev-parse HEAD 2>/dev/null)"
  there="$(with_timeout 15 git -C "$FLOW_DIR" ls-remote origin HEAD 2>/dev/null | cut -f1)"
  if [ -z "$there" ]; then
    row skip "flow-mcp version" "couldn't reach GitHub to compare"
  elif [ "$here" = "$there" ] || git -C "$FLOW_DIR" merge-base --is-ancestor "$there" HEAD 2>/dev/null; then
    row ok "flow-mcp version" "up to date with GitHub"
  else
    row warn "flow-mcp version" "behind GitHub: an old copy breaks when Flow changes its page" \
"cd \"$(h "$FLOW_DIR")\" && git pull && npm install && npm run build
Then in Claude Code: /mcp → flow → Reconnect. If git pull refuses (local changes), send the message to Oussama."
  fi
fi
# An update only counts once the Flow server restarts: a server started before the last build still runs the old code
# (the zakham run, 2026-12-13: updated and built, the server kept the old code until Claude reconnected it).
if [ -f "$FLOW_DIR/dist/index.js" ]; then
  built="$(stat -f %m "$FLOW_DIR/dist/index.js" 2>/dev/null)"
  running=0; stale=0
  while read -r _pid wd mon day tm yr; do
    st="$(LC_ALL=C date -j -f "%a %b %d %T %Y" "$wd $mon $day $tm $yr" +%s 2>/dev/null)" || continue
    running=1
    [ -n "$built" ] && [ "$st" -lt "$built" ] && stale=1
  done < <(LC_ALL=C ps -axo pid=,lstart=,command= | grep -F "$FLOW_DIR/dist/index.js" | grep -v grep)
  if [ $stale = 1 ]; then
    row warn "flow-mcp running" "the Flow server started before the last update: it still runs the old code" \
"In Claude Code: /mcp → flow → Reconnect, in every open Claude window. If it stays: quit Claude Code (and VS Code)
and the Claude app completely, then open them again."
  elif [ $running = 1 ]; then
    row ok "flow-mcp running" "the Flow server runs the current build"
  fi
fi

# 10. flow-mcp connected to Claude Code ---------------------------------------------------------------------------
ADD="claude mcp add flow -s user -- node \"$(h "$FLOW_DIR")/dist/index.js\"
Then quit Claude Code (and VS Code) completely and open it again."
CFG="${CLAUDE_CONFIG_DIR:-$HOME}/.claude.json"
if have claude; then
  out="$(with_timeout 25 claude mcp get flow 2>&1)"
  if echo "$out" | grep -q "Connected"; then
    row ok "Flow in Claude Code" "connected"
  elif echo "$out" | grep -qiE "No MCP server|not found"; then
    row bad "Flow in Claude Code" "not connected" "$ADD"
  elif [ -z "$out" ]; then
    row warn "Flow in Claude Code" "the check timed out" "Ask Claude to run flow_status: it answers if Flow is connected."
  else
    row bad "Flow in Claude Code" "registered but won't start: $(echo "$out" | grep -iE 'status|error' | head -1 | sed 's/^ *//' | cut -c1-60)" \
"Check flow-mcp above, then: claude mcp remove flow -s user
$ADD"
  fi
elif [ -f "$CFG" ] && plutil -extract mcpServers.flow.command raw -o - "$CFG" >/dev/null 2>&1; then
  target="$(plutil -extract mcpServers.flow.args.0 raw -o - "$CFG" 2>/dev/null)"
  if [ -f "$target" ]; then
    row ok "Flow in Claude Code" "registered (connection is checked with flow_status)"
  else
    row bad "Flow in Claude Code" "registered, but it points to a missing file: $target" \
"claude mcp remove flow -s user
$ADD"
  fi
else
  row bad "Flow in Claude Code" "not connected" "$ADD"
fi

# 11. Flow sign-in (Google account in flow-mcp's own Chrome profile) ---------------------------------------------
PROFILE="$FLOW_HOME/chrome-profile"
LOGIN="cd \"$(h "$FLOW_DIR")\" && npm run login
A separate Chrome window opens: sign in to Google there, open or create a Flow project, leave the window open."
if [ ! -d "$PROFILE" ]; then
  row bad "Flow sign-in" "never signed in" "$LOGIN"
else
  db=""
  for c in "$PROFILE/Default/Network/Cookies" "$PROFILE/Default/Cookies"; do [ -f "$c" ] && { db="$c"; break; }; done
  n=""
  # Counts Google's sign-in cookies by name only; their values are encrypted and never read.
  [ -n "$db" ] && n="$(sqlite3 "file:$db?immutable=1" "select count(*) from cookies where host_key like '%google.com' and name in ('SID','__Secure-1PSID')" 2>/dev/null)"
  if [ -n "$n" ] && [ "$n" -gt 0 ] 2>/dev/null; then
    row ok "Flow sign-in" "signed in to Google in Flow's Chrome"
  elif [ "$n" = 0 ]; then
    row bad "Flow sign-in" "Flow's Chrome is not signed in" "$LOGIN"
  else
    row warn "Flow sign-in" "can't tell from here" "Ask Claude to run flow_status: it shows whether you are signed in."
  fi
fi

# 11b. The Flow queue: flow-mcp answers, and no clip is stuck "running" (flowq.py talks to flow-mcp's local API) -----
if [ -n "$KIT" ] && [ -f "$KIT/flowq.py" ] && have python3 && [ -f "$FLOW_HOME/token" ]; then
  q="$(with_timeout 30 python3 "$KIT/flowq.py" check 2>&1 | tail -1)"; qrc=$?
  case "$q" in
    "✅ "*) row ok "Flow queue" "${q#✅ }" ;;
    *"stuck"*) row bad "Flow queue" "a clip has been running too long: flow-mcp is stuck" \
"In Claude Code type /mcp, choose the flow server and Reconnect (or quit and reopen Claude Code).
Then ask Claude to run flowq.py recover: Flow often finished the clip, and it is saved without new credits." ;;
    *"doesn't answer"*|*"restarted"*) row skip "Flow queue" "flow-mcp isn't running in a Claude Code session right now" \
"It starts with Claude Code. If Claude says Flow doesn't answer: /mcp → flow → Reconnect." ;;
    *"signed out"*) row bad "Flow queue" "Flow is signed out" "$LOGIN" ;;
    *) row warn "Flow queue" "$(echo "${q#❌ }" | cut -c1-70)" "Ask Claude to run flow_status." ;;
  esac
else
  row skip "Flow queue" "checked once flow-mcp has run in Claude Code"
fi

# 12. Thmanyah Sans (the renderers silently fall back to the system font without it, so check the file) -----------
fonts="$(find "$HOME/Library/Fonts" /Library/Fonts -maxdepth 2 -iname '*thmanyah*sans*' 2>/dev/null)"
if [ -n "$fonts" ]; then
  row ok "Thmanyah Sans font" "$(echo "$fonts" | wc -l | tr -d ' ') file(s) installed"
else
  row bad "Thmanyah Sans font" "not installed (text would come out in the wrong font)" \
"Download it free from https://font.thmanyah.com/ (the official site; commercial use allowed),
then double-click each .otf file and click Install."
fi

# 13. Fish Audio key ------------------------------------------------------------------------------------------------
if [ -n "${FISH_API_KEY:+x}" ]; then   # :+x so even a bash -x trace never shows the key
  row ok "FISH_API_KEY" "set (hidden)"
else
  saved=""
  for f in .zshrc .zprofile .zshenv .bash_profile .bashrc; do
    grep -qs "FISH_API_KEY" "$HOME/$f" && { saved="~/$f"; break; }
  done
  if [ -n "$saved" ]; then
    fishrow bad "FISH_API_KEY" "saved in $saved but not loaded in this window" \
"Quit Claude Code (and VS Code) completely and open it again."
  else
    fishrow bad "FISH_API_KEY" "not set" \
"1. Get a key: https://fish.audio/app/api-keys (sign in, create a key; it is shown only once).
2. In the Terminal app (never in the chat), run this and paste the key when it asks (it stays hidden):
   read -s \"k?Fish Audio key: \" && echo \"export FISH_API_KEY='\$k'\" >> ~/.zshrc && unset k && echo saved
3. Quit Claude Code (and VS Code) completely and open it again."
  fi
fi

# 13b. Gemini key: optional. Fish stays the default voice source; with this key, animation can use Gemini's voices too.
if [ -n "${GEMINI_API_KEY:+x}" ]; then
  row ok "GEMINI_API_KEY" "set (hidden): Gemini voices are offered next to Fish"
else
  row skip "GEMINI_API_KEY" "not set (optional: only for Gemini voices; Fish voices work without it)" \
"Only if you want Gemini's voices as well: creative-setup, step 4b."
fi

# 14. Swift renderers (built on this Mac; they also build themselves the first time an edit needs them) -----------
if [ $CLT = 0 ]; then
  row skip "Edit-kit tools" "need the Command Line Tools first"
elif [ -z "$KIT" ]; then
  row bad "Edit-kit tools" "the pack's edit-kit folder is missing" "Reinstall the pack: /plugin install creative-pack@oussama-creative-skills"
else
  stale=""
  for f in "$KIT"/*.swift; do
    b="$BIN/$(basename "$f" .swift)"
    { [ -x "$b" ] && [ ! "$f" -nt "$b" ]; } || stale="$stale $(basename "$f" .swift)"
  done
  if [ -z "$stale" ]; then row ok "Edit-kit tools" "built in $BIN"
  else row warn "Edit-kit tools" "not built yet:$stale" "bash \"$(h "$KIT")/build.sh\"   (about a minute; edits also run it by themselves)"; fi
fi

# 15. Optional --------------------------------------------------------------------------------------------------------
if have gh && gh auth status >/dev/null 2>&1; then
  row ok "GitHub (gh)" "signed in: pack updates work"
elif have gh; then
  row warn "GitHub (gh)" "not signed in: pack updates will fail" "gh auth login   then   gh auth setup-git"
else
  row warn "GitHub (gh)" "not installed: needed to download pack updates" "$BI gh   then   gh auth login   then   gh auth setup-git"
fi
if [ -f "$HOME/.claude/skills/hyperframes/SKILL.md" ]; then
  row ok "HyperFrames" "installed (optional: media-use can find sounds for animation ads)"
else
  row skip "HyperFrames" "optional (animation ads find their sounds with their own sounds.py)"
fi

# Summary --------------------------------------------------------------------------------------------------------------
echo
printf ' Result: %d ✅   %d ❌   %d ⚠️\n' "$n_ok" "$n_bad" "$n_warn"
if [ $n_bad -gt 0 ]; then
  echo " Not ready yet. Fix the ❌ lines from the top down: some need the one above them."
  echo " In Claude Code, run /creative-pack:creative-setup and it walks you through them one at a time."
  exit 1
fi
if [ -n "$FOR" ]; then echo " Ready: every tool $FOR needs is here."; else echo " Ready: every tool the ad skills need is here."; fi
exit 0
