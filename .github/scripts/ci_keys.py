#!/usr/bin/env python3
"""ci_keys.py: does this CI job see the repository's voice key, and does the provider accept it?

  python3 ci_keys.py           checks FISH_API_KEY (a repository secret, passed to the step as an env variable)

Prints "set" or "missing" and the provider's HTTP answer, never the key. GitHub hides secrets in the log as well.
The check reads Fish Audio's credit endpoint, which costs nothing. Exit 1 when the key is missing or refused.
"""
import os
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def fish(key):
    req = urllib.request.Request("https://api.fish.audio/wallet/self/api-credit",
                                 headers={"Authorization": "Bearer " + key})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except OSError as e:
        return f"no answer ({type(e).__name__})"


key = os.environ.get("FISH_API_KEY", "")
if not key:
    print("FISH_API_KEY: missing. Add it under Settings > Secrets and variables > Actions, and pass it to this step.")
    sys.exit(1)
status = fish(key)
print(f"FISH_API_KEY: set; Fish Audio answered {status}" + (" (key accepted)" if status == 200 else ""))
sys.exit(0 if status == 200 else 1)
