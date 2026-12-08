#!/usr/bin/env python3
"""Publish the cron BTC report to the GitHub Pages site repo.

Usage: python3 publish.py ~/.hermes/cron/btc_infographic/report.json [more.json ...]
Last path wins (pass the newest report last). Copies it to <repo>/data.json,
commits and pushes if the content changed.
"""
import json
import os
import subprocess
import sys
import datetime

REPO = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(REPO, "data.json")


def git(*args):
    return subprocess.run(["git"] + list(args), cwd=REPO,
                          capture_output=True, text=True)


def main():
    if len(sys.argv) < 2:
        print("usage: publish.py report.json [report.json ...]")
        return 2
    src = sys.argv[-1]
    with open(src) as f:
        rep = json.load(f)

    # compare WITHOUT the publish stamp, so an unchanged report is a no-op
    body = json.dumps(rep, ensure_ascii=False, indent=1, sort_keys=True)
    old = ""
    if os.path.exists(DATA):
        try:
            old_rep = json.load(open(DATA))
            old_rep.pop("published_at", None)
            old = json.dumps(old_rep, ensure_ascii=False, indent=1, sort_keys=True)
        except Exception:
            old = ""
    if body == old:
        print("data.json unchanged — nothing to publish")
        return 0

    rep["published_at"] = datetime.datetime.now(
        datetime.timezone(datetime.timedelta(hours=8))
    ).strftime("%Y-%m-%d %H:%M CST")
    new = json.dumps(rep, ensure_ascii=False, indent=1)
    with open(DATA, "w") as f:
        f.write(new + "\n")

    git("add", "data.json")
    r = git("commit", "-m", "data: BTC %s" % rep.get("fetch_time", ""))
    if r.returncode != 0 and "nothing to commit" not in r.stdout:
        print("commit failed:", r.stdout, r.stderr)
        return 1
    p = git("push", "origin", "HEAD")
    print("push:", (p.stdout or p.stderr).strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
