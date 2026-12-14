#!/usr/bin/env python3
"""ci_font.py: the font CI renders with, IBM Plex Sans Arabic Regular (SIL Open Font License 1.1).

Thmanyah Sans may only be used on the user's own devices, so it never goes to a CI machine. CI renders the overlay
gallery in Plex and compares it with references rendered in Plex on a Mac (tests/refs/plex): the layout code is the
same whatever the font. Downloads the file at a pinned commit, checks its SHA-256, and sets CREATIVE_PACK_FONT for
the next steps. Kept in ~/.cache/ci-fonts (cached by the workflow).
"""
import hashlib
import os
import urllib.request

URL = ("https://raw.githubusercontent.com/IBM/plex/c5f949677f6f163e8dfe98ca2c326bd48b42fa1b/"
       "packages/plex-sans-arabic/fonts/complete/otf/IBMPlexSansArabic-Regular.otf")
SHA256 = "e6e883f90f8feb9bca05186b56b5425f31bb4e21bde7b2111ad981f1f54dbe39"
PATH = os.path.join(os.path.expanduser("~"), ".cache", "ci-fonts", "IBMPlexSansArabic-Regular.otf")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


if not (os.path.isfile(PATH) and sha(PATH) == SHA256):
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    urllib.request.urlretrieve(URL, PATH)
    if sha(PATH) != SHA256:
        os.remove(PATH)
        raise SystemExit("the downloaded font doesn't match its pinned SHA-256")
    print("downloaded", PATH)
else:
    print("cached", PATH)
with open(os.environ.get("GITHUB_ENV", os.devnull), "a", encoding="utf-8") as f:
    f.write(f"CREATIVE_PACK_FONT={PATH}\n")
