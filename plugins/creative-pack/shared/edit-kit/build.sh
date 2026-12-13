#!/bin/bash
# Compile the Swift renderers in this folder (macOS only). Run it before the first edit and again after a pack
# update: it only rebuilds a tool whose .swift file is newer than its binary.
#   bash "${CLAUDE_PLUGIN_ROOT}/shared/edit-kit/build.sh"   -> prints the folder that holds the binaries
# Binaries go to $CREATIVE_PACK_BIN (default ~/.cache/creative-pack/bin), never into the plugin or the repo.
set -euo pipefail

[ "$(uname)" = "Darwin" ] || { echo "The renderers need macOS (AppKit, Vision). See ROADMAP.md." >&2; exit 1; }
command -v swiftc >/dev/null || { echo "swiftc not found. Run: xcode-select --install" >&2; exit 1; }

SRC="$(cd "$(dirname "$0")" && pwd)"
BIN="${CREATIVE_PACK_BIN:-$HOME/.cache/creative-pack/bin}"
mkdir -p "$BIN"

for f in "$SRC"/*.swift; do
  name="$(basename "$f" .swift)"
  if [ ! -x "$BIN/$name" ] || [ "$f" -nt "$BIN/$name" ]; then
    echo "building $name" >&2
    swiftc -O "$f" -o "$BIN/$name" >&2
  fi
done

echo "$BIN"
